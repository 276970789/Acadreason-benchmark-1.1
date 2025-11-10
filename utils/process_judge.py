from client import get_response
from json_utils import load_jsonl
from parse_utils import parse_judge_json, format_checklist
from prompts import judge
import json
import os
import yaml
from tqdm import tqdm
from concurrent.futures import ProcessPoolExecutor, as_completed


def _judge_one(job: dict) -> dict:
    """执行单条判分"""
    try:
        checklist_str = format_checklist(job["checklist"])
        prompt = judge(job["query"], checklist_str, job["attempted_answer"], job["golden_truth"])
        response = get_response(prompt, job["model"])
        
        parsed, err = parse_judge_json(response)
        result = dict(job["base_item"])
        result.update({
            "judge_model": job["model"],
            "judge_raw": response
        })
        
        if parsed:
            result.update({
                "judge_json": parsed,
                "judge_aspect_1_analysis": parsed.get("aspect_1_analysis"),
                "judge_aspect_1_score": parsed.get("aspect_1_score"),
                "judge_aspect_2_scores": parsed.get("aspect_2_scores")
            })
            aspect2 = parsed.get("aspect_2_scores")
            if isinstance(aspect2, list) and job["checklist_len"] and len(aspect2) != job["checklist_len"]:
                result["judge_warn"] = f"checklist_mismatch: {len(aspect2)} vs {job['checklist_len']}"
        else:
            result["judge_parse_error"] = err
        return result
    except Exception as e:
        return {**job["base_item"], "judge_model": job["model"], "judge_error": str(e)}


def _merge_fields(item, official_index, official_fields, resume_key, input_field):
    """合并推理结果和官方数据字段"""
    item_id = item.get(resume_key)
    off = official_index.get(item_id, {})
    return {
        "query": off.get(official_fields.get("query", "query"), item.get("query", "")),
        "golden_truth": off.get(official_fields.get("golden", "golden_truth"), item.get("golden_truth", "")),
        "checklist": off.get(official_fields.get("checklist", "checklist"), item.get("checklist")),
        "attempted_answer": item.get(input_field) or item.get("infer_response") or item.get("response") or ""
    }


def process_judge(experiment_name: str, resume: bool = True) -> None:
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    exp = config["experiments"][experiment_name]
    defaults = config["defaults"]

    max_workers = max(1, min(defaults.get("max_workers", 50), os.cpu_count() or 1))
    resume_key = exp.get("resume_key", "task_id")
    input_field = exp.get("input_field", "infer_response")

    infer_dir = defaults["output_config"]["infer_dir"]
    judge_dir = defaults["output_config"]["judge_dir"]
    filename_fmt = defaults["output_config"]["filename_format"]

    official_fields = exp.get("official_fields", {"query": "query", "golden": "golden_truth", "checklist": "checklist"})
    official_index = {}
    if exp.get("official_data") and os.path.exists(exp["official_data"]):
        official_index = {it.get(resume_key): it for it in load_jsonl(exp["official_data"])}

    # 获取待判分的文件列表
    input_data = exp["input_data"]
    infer_files = []
    
    # 判断是文件夹还是单个文件
    folder_path = os.path.join(infer_dir, input_data)
    if os.path.isdir(folder_path):
        # 是文件夹：扫描所有 .jsonl 文件
        for filename in os.listdir(folder_path):
            if filename.endswith(".jsonl"):
                infer_files.append({
                    "path": os.path.join(folder_path, filename),
                    "name": filename.replace(".jsonl", "")
                })
        print(f"扫描到 {len(infer_files)} 个推理结果文件")
    elif os.path.isfile(folder_path + ".jsonl"):
        # 是单个文件
        infer_files.append({
            "path": folder_path + ".jsonl",
            "name": input_data
        })
    else:
        raise FileNotFoundError(f"找不到推理结果: {folder_path}")

    # 对每个推理结果文件进行判分
    for infer_file in infer_files:
        infer_path = infer_file["path"]
        result_name = infer_file["name"]
        
        out_path = os.path.join(judge_dir, experiment_name, f"{result_name}.jsonl")
        
        print(f"\n处理: {result_name}")

        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        data = load_jsonl(infer_path)

        if resume and os.path.exists(out_path):
            completed_ids = {it.get(resume_key) for it in load_jsonl(out_path)}
            data = [it for it in data if it.get(resume_key) not in completed_ids]
            print(f"  Resume: {len(completed_ids)} 已完成, {len(data)} 待处理")
        else:
            print(f"  新运行: {len(data)} 待处理")
        
        if not data:
            print(f"  跳过: 无待处理数据")
            continue
        
        # 提取模型名（从文件名中识别）
        model_name = result_name.split("_")[-1] if "_" in result_name else result_name
        
        jobs = []
        for item in data:
            fields = _merge_fields(item, official_index, official_fields, resume_key, input_field)
            ck = fields["checklist"]
            jobs.append({
                "model": model_name,
                "base_item": item,
                "checklist_len": len(ck) if isinstance(ck, list) else (len(ck) if isinstance(ck, dict) else 0),
                **fields
            })
        
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_judge_one, job) for job in jobs]
                with open(out_path, "a", encoding="utf-8") as f:
                for future in tqdm(as_completed(futures), total=len(futures), desc=result_name):
                    f.write(json.dumps(future.result(), ensure_ascii=False) + "\n")
                        f.flush()

        print(f"  完成: {len(jobs)} 条")


def main():
    process_judge("judge_test", resume=True)


if __name__ == "__main__":
    main()



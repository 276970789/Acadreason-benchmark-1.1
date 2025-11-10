from client import get_response
from json_utils import load_jsonl, save_jsonl
from prompts import infer, judge, infer_1, infer_2, infer_3, infer_4
import json
import os
import yaml
from tqdm import tqdm
from concurrent.futures import ProcessPoolExecutor, as_completed

PROMPT_FUNCTIONS = {
    "infer": infer,
    "infer_1": infer_1,
    "infer_2": infer_2,
    "infer_3": infer_3,
    "infer_4": infer_4,
    "judge": judge,
}


def _infer_one(model_name: str, prompt_name: str, input_field: str, item: dict) -> dict:
    try:
        prompt_func = PROMPT_FUNCTIONS[prompt_name]
        user_input = item.get(input_field, "")
        prompt = prompt_func(user_input)
        response = get_response(prompt, model_name)

        result = dict(item)
        result["infer_response"] = response
        result["infer_model"] = model_name
        return result
    except Exception as e:
        result = dict(item)
        result["infer_response"] = None
        result["infer_model"] = model_name
        result["infer_error"] = str(e)
        return result


def process_infer(experiment_name: str, resume: bool = True) -> None:
    # 1. 加载配置和数据
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    exp = config["experiments"][experiment_name]
    defaults = config["defaults"]

    prompt_name = exp["prompt"]
    resume_key = exp.get("resume_key", "task_id")
    input_field = exp["input_field"]

    data = load_jsonl(exp["input_data"])

    # 并发进程数：从配置读取，但不超过 CPU 核心数
    cpu_cnt = os.cpu_count() or 1
    cfg_workers = defaults.get("max_workers", cpu_cnt)
    max_workers = max(1, min(int(cfg_workers), int(cpu_cnt)))
    print(f"max_workers: {max_workers}")

    # 2. 对每个模型运行推理
    for model_name in exp["models"]:
        # 2.1 输出路径
        out_dir = defaults["output_config"]["infer_dir"]
        filename_fmt = defaults["output_config"]["filename_format"]
        out_path = os.path.join(
            out_dir,
            experiment_name,
            filename_fmt.format(experiment_name=experiment_name,
                                model_name=model_name))

        os.makedirs(os.path.dirname(out_path), exist_ok=True)

        # 2.2 Resume：读已完成，过滤数据
        existing_results = []
        if resume and os.path.exists(out_path):
            existing_results = load_jsonl(out_path)
            completed_ids = {item.get(resume_key) for item in existing_results}
            data_to_process = [
                item for item in data
                if item.get(resume_key) not in completed_ids
            ]
            print(
                f"Resume: {len(completed_ids)} completed, {len(data_to_process)} to process"
            )
        else:
            data_to_process = data
            print(f"New run: {len(data_to_process)} tasks to process")

        # 2.3 多进程处理
        completed_count = 0
        if data_to_process:
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
                futures = [
                    executor.submit(_infer_one, model_name, prompt_name,
                                    input_field, item)
                    for item in data_to_process
                ]
        # 2.4 合并并保存
                with open(out_path, 'a', encoding='utf-8') as f:
                    for future in tqdm(as_completed(futures),
                                      total=len(futures),
                                      desc=f"{model_name}"):
                        result = future.result()
                        # 立即追加保存
                        f.write(json.dumps(result, ensure_ascii=False) + '\n')
                        f.flush()  # 强制刷新到磁盘
                        completed_count += 1
        print(f"Saved: {completed_count} total\n")


def main():
    process_infer("infer_test", resume=True)


if __name__ == "__main__":
    main()

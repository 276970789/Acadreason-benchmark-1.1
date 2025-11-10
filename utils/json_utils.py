import json

# ========== JSONL ==========
def load_jsonl(file_path):
    """读 jsonl"""
    with open(file_path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def save_jsonl(data, file_path):
    """存 jsonl"""
    with open(file_path, "w", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

# ========== JSON ==========
def load_json(file_path):
    """读 json"""
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(data, file_path):
    """存 json"""
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ========== 格式转换 ==========
def json_to_jsonl(json_file, jsonl_file):
    """json 转 jsonl"""
    data = load_json(json_file)
    save_jsonl(data, jsonl_file)

def jsonl_to_json(jsonl_file, json_file):
    """jsonl 转 json"""
    data = load_jsonl(jsonl_file)
    save_json(data, json_file)
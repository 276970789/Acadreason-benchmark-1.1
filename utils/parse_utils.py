import json
from json_repair import repair_json


def parse_judge_json(text: str):
    """从模型输出中提取并修复 JSON。返回 (obj, error_str)"""
    if not text:
        return None, "empty_response"
    
    try:
        repaired = repair_json(text)
        result = json.loads(repaired)
        return result, None
    except Exception as e:
        return None, f"json_repair_failed: {str(e)}"


def format_checklist(checklist_value):
    """格式化 checklist 为字符串"""
    if checklist_value is None:
        return ""
    if isinstance(checklist_value, list):
        return "\n".join([f"- {str(x)}" for x in checklist_value])
    return str(checklist_value)


def main():
    text = """
    {
        "aspect_1_analysis": "Give the reason on how to score the aspect 1",
        "aspect_1_score": 0, 
        "aspect_2_scores": [ 
            { "item_1_analysis": "Reason for score on checklist item 1", "item_1_score": 0 },
            { "item_2_analysis": "Reason for score on checklist item 2", "item_2_score": 0 }
        ]
    }
    """

    parsed, err = parse_judge_json(text)
    print(parsed)
    print(err)


if __name__ == "__main__":
    main()


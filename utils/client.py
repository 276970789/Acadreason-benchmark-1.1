import openai
from dotenv import load_dotenv
import os
import yaml
import re

def replace_env_vars(text):
    """替换字符串中的 ${变量名} 为环境变量的实际值"""
    def replacer(match):
        var_name = match.group(1)  # 提取 ${} 中间的变量名
        return os.getenv(var_name, '')  # 从环境变量获取值
    return re.sub(r'\$\{(\w+)\}', replacer, text)

def get_response(content, model_name):
    load_dotenv()
    
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    
    model_config = config["models"][model_name]
    api_key = replace_env_vars(model_config["api_key"])
    base_url = replace_env_vars(model_config["base_url"])
    
    client = openai.OpenAI(api_key=api_key, base_url=base_url)
    
    response = client.chat.completions.create(
        model=model_config["model"],
        messages=[{"role": "user", "content": content}]
    )
    
    return response.choices[0].message.content
def main():
    # 测试
    test_content = "简单介绍下你自己"
    test_model_name = "deepseek31"
    print(get_response(test_content, test_model_name))

if __name__ == "__main__":
    main()
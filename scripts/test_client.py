import openai
from dotenv import load_dotenv
import os

load_dotenv()

client = openai.OpenAI(
    api_key=os.getenv("uni_key"),
    base_url=os.getenv("uni_url")
)
response = client.chat.completions.create(model="deepseek-v3.1",
                                          messages=[{
                                              "role": "user",
                                              "content": "简单介绍下你自己"
                                          }])
print(response.choices[0].message.content)

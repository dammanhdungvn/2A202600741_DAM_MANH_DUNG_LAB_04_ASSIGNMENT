import os
import sys
from pathlib import Path
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "starter_v0"))
from env_loader import load_lab_env
from tools import load_tool_declarations, to_openai_tools

load_lab_env(Path(__file__).resolve().parents[2] / "starter_v0")

api_key = os.getenv("QWEN_API_KEY")
base_url = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
model = "qwen3.6-flash"

system_prompt = Path(__file__).resolve().parents[2].joinpath("starter_v0", "artifacts", "system_prompt.md").read_text(encoding="utf-8")
tool_decls = load_tool_declarations(Path(__file__).resolve().parents[2].joinpath("starter_v0", "artifacts", "tools.yaml"))
openai_tools = to_openai_tools(tool_decls)

client = OpenAI(api_key=api_key, base_url=base_url)

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Gửi kết quả nghiên cứu này cho nhóm qua Telegram nhé"}
]

print("Calling Qwen for G03 query...")
try:
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=openai_tools,
        temperature=0.0,
        tool_choice="auto"
    )
    print("SUCCESS!")
    print("Content:", resp.choices[0].message.content)
    print("Tool calls:", resp.choices[0].message.tool_calls)
except Exception as e:
    print("FAILED with error:", str(e))

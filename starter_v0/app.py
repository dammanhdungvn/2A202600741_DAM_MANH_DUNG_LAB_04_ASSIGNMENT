from __future__ import annotations

import os
from pathlib import Path
import streamlit as st

# Configure page layout first
st.set_page_config(
    page_title="Qwen Research Agent UI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

from env_loader import load_lab_env
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from agent import ResearchAgent

ROOT = Path(__file__).parent
load_lab_env(ROOT)

# Load configuration files
@st.cache_data
def load_agent_configs():
    system_prompt = (ROOT / "artifacts" / "system_prompt.md").read_text(encoding="utf-8")
    tool_decls = load_tool_declarations(ROOT / "artifacts" / "tools.yaml")
    openai_tools = to_openai_tools(tool_decls)
    return system_prompt, openai_tools, tool_decls

system_prompt, openai_tools, tool_decls = load_agent_configs()

# Initialize session states
if "messages" not in st.session_state:
    st.session_state.messages = []

# Header
st.title("🤖 Qwen Research Agent")
st.caption("Senior AI Engineering Lab 04 — Powered by `qwen3.6-flash` (MaaS)")

# Sidebar information
with st.sidebar:
    st.header("👤 Học viên")
    st.write("**Đàm Mạnh Dũng**")
    st.write("MSSV: `2A202600741`")
    st.markdown("---")
    st.header("🔧 Công cụ của Agent")
    st.write("Agent có quyền truy cập vào các công cụ sau:")
    for tool in tool_decls:
        with st.expander(f"`{tool['name']}`"):
            st.write(tool.get("description", "Không có mô tả."))

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "tool_calls" in msg and msg["tool_calls"]:
            for call in msg["tool_calls"]:
                with st.expander(f"🛠️ Gọi công cụ: `{call['name']}`", expanded=False):
                    st.json(call["args"])
        if "tool_results" in msg and msg["tool_results"]:
            for res in msg["tool_results"]:
                with st.expander(f"📥 Kết quả từ `{res['tool']}`", expanded=False):
                    st.json(res["result"])

# User Input
if prompt := st.chat_input("Nhập câu hỏi nghiên cứu của bạn tại đây..."):
    # Display user message
    st.chat_message("user").write(prompt)
    
    # Format messages for the agent (using chat history)
    agent_messages = []
    for msg in st.session_state.messages:
        agent_messages.append({"role": msg["role"], "content": msg["content"]})
    agent_messages.append({"role": "user", "content": prompt})
    
    # Run Agent
    with st.spinner("Agent đang suy nghĩ và thực thi công cụ..."):
        provider = make_provider("openai")
        agent = ResearchAgent(provider, system_prompt=system_prompt, tools=openai_tools)
        
        # Decide tool choice
        # Standard run uses auto (mapped from required/auto in QwenProvider)
        run_res = agent.run(agent_messages)
        
    # Display assistant response
    with st.chat_message("assistant"):
        if run_res.tool_calls:
            for call in run_res.tool_calls:
                with st.expander(f"🛠️ Gọi công cụ: `{call.name}`", expanded=True):
                    st.json(call.args)
        
        if run_res.tool_results:
            for res in run_res.tool_results:
                with st.expander(f"📥 Kết quả từ `{res['tool']}`", expanded=True):
                    st.json(res["result"])
        
        if run_res.text:
            st.write(run_res.text)
        else:
            st.write("*[Agent hoàn thành thực thi công cụ mà không trả về văn bản]*")

    # Save to history
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    st.session_state.messages.append({
        "role": "assistant",
        "content": run_res.text or "",
        "tool_calls": [{"name": c.name, "args": c.args} for c in run_res.tool_calls],
        "tool_results": run_res.tool_results
    })

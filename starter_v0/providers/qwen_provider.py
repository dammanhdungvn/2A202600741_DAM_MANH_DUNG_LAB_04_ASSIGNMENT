from __future__ import annotations

import os
import re
from typing import Any
from providers.openai_provider import OpenAIProvider


from providers.base import ModelResponse


class QwenProvider(OpenAIProvider):
    """Qwen Chat Completions provider using Model Studio (DashScope) MaaS endpoint."""

    def __init__(self) -> None:
        # Read API key from env
        api_key = os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            # Check if there is a root .env we can read manually
            # env_loader usually sets it, but just in case:
            api_key = ""

        # Extract Workspace ID from workspace key format (sk-ws-{WorkspaceId}.{KeyId}.{Secret})
        workspace_id = None
        if api_key.startswith("sk-ws-"):
            match = re.match(r"^sk-ws-([^.]+)", api_key)
            if match:
                workspace_id = match.group(1)

        base_url = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"

        # Initialize parent OpenAIProvider with Qwen specific parameters
        super().__init__(
            api_key_env="QWEN_API_KEY",
            base_url=base_url,
            default_model="qwen3.6-flash",
        )
        
        # Override key env in case it is set as DASHSCOPE_API_KEY
        if not os.getenv("QWEN_API_KEY") and os.getenv("DASHSCOPE_API_KEY"):
            self.api_key_env = "DASHSCOPE_API_KEY"

    def complete(
        self,
        messages: list[dict[str, str]],
        tools: list[dict[str, Any]] | None = None,
        *,
        model: str | None = None,
        temperature: float = 0.0,
        tool_choice: Any | None = None,
    ) -> ModelResponse:
        # DashScope/Qwen in thinking mode does not support tool_choice="required".
        # We map it to "auto" to prevent HTTP 400 errors while still allowing tool routing.
        if tool_choice == "required":
            tool_choice = "auto"
        return super().complete(
            messages,
            tools,
            model=model,
            temperature=temperature,
            tool_choice=tool_choice,
        )

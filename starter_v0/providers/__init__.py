from providers.qwen_provider import QwenProvider


def make_provider(name: str):
    # Always return QwenProvider to use the local Qwen key and model
    return QwenProvider()


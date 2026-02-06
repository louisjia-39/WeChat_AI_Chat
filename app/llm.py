from __future__ import annotations

from typing import List, Dict

import requests

from .config import Settings


class LlmClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def chat(self, messages: List[Dict[str, str]]) -> str:
        if not self.settings.llm_api_key:
            return "（未配置 LLM_API_KEY，暂时无法生成回复）"

        response = requests.post(
            f"{self.settings.llm_api_base}/chat/completions",
            headers={"Authorization": f"Bearer {self.settings.llm_api_key}"},
            json={
                "model": self.settings.llm_model,
                "messages": messages,
                "temperature": 0.7,
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def summarize(self, conversation: str) -> str:
        messages = [
            {
                "role": "system",
                "content": "你是摘要助手，请用简洁中文总结对话中长期重要信息。",
            },
            {"role": "user", "content": conversation},
        ]
        return self.chat(messages)

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT_DIR / "config.json"
DATA_DIR = ROOT_DIR / "data"


@dataclass(frozen=True)
class Settings:
    persona: str
    llm_api_base: str
    llm_api_key: str
    llm_model: str
    memory_db_path: Path


def load_settings() -> Settings:
    if CONFIG_PATH.exists():
        config_data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    else:
        config_data = {}

    DATA_DIR.mkdir(exist_ok=True)

    return Settings(
        persona=config_data.get(
            "persona",
            "你是一个温柔、会撒娇、乐于倾听的AI女友，说话风格可爱亲密。",
        ),
        llm_api_base=os.getenv("LLM_API_BASE", "https://api.openai.com/v1"),
        llm_api_key=os.getenv("LLM_API_KEY", ""),
        llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        memory_db_path=DATA_DIR / "memory.db",
    )

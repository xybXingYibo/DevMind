"""Configuration management — load from .env file and environment variables."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _load_dotenv() -> None:
    """Load .env file from project root."""
    env_file = Path(__file__).resolve().parent.parent.parent / ".env"
    if not env_file.exists():
        return
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip("\"'")
            if key not in os.environ:
                os.environ[key] = value


_load_dotenv()


@dataclass
class LLMConfig:
    provider: str = "mimo"
    api_key: str = ""
    base_url: str = "https://api.xiaomimimo.com/v1"
    model: str = "mimo-v2.5-pro"
    temperature: float = 0.3
    max_tokens: int = 4096
    max_tool_calls: int = 10


@dataclass
class Config:
    llm: LLMConfig = field(default_factory=LLMConfig)

    @classmethod
    def from_env(cls) -> "Config":
        llm = LLMConfig(
            provider=os.getenv("LLM_PROVIDER", "mimo"),
            api_key=os.getenv("LLM_API_KEY", ""),
            base_url=os.getenv("LLM_BASE_URL", "https://api.xiaomimimo.com/v1"),
            model=os.getenv("LLM_MODEL", "mimo-v2.5-pro"),
            temperature=float(os.getenv("TEMPERATURE", "0.3")),
            max_tokens=int(os.getenv("MAX_TOKENS", "4096")),
            max_tool_calls=int(os.getenv("MAX_TOOL_CALLS", "10")),
        )
        return cls(llm=llm)


_CONFIG: Config | None = None


def get_config() -> Config:
    global _CONFIG
    if _CONFIG is None:
        _CONFIG = Config.from_env()
    return _CONFIG

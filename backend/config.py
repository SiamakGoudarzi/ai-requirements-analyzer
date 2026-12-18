import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)
    model: str
    timeout_seconds: int
    max_output_tokens: int


def get_settings() -> Settings:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(env_path, override=False)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "").strip()
    timeout_seconds = int(os.getenv("OPENAI_TIMEOUT_SECONDS", "25"))
    max_output_tokens = int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "6000"))

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    if not model:
        raise ValueError("OPENAI_MODEL is not configured.")

    if timeout_seconds <= 0:
        raise ValueError("Timeout must be greater than zero.")

    if max_output_tokens <= 0:
        raise ValueError("Maximum output tokens must be greater than zero.")

    return Settings(
        api_key=api_key,
        model=model,
        timeout_seconds=timeout_seconds,
        max_output_tokens=max_output_tokens
    )
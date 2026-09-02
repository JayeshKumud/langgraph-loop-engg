import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass(frozen=True)
class Settings:
    llm_gen_model_groq: str = os.getenv("LLM_GEN_MODEL_GROQ", "qwen/qwen3.6-27b")
    llm_review_model_groq: str = os.getenv("LLM_REVIEW_MODEL", "meta-llama/llama-prompt-guard-2-22m")

    max_tokens: int = int(os.getenv("MAX_TOKENS", "200"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.2"))

    max_revisions: int = int(os.getenv("MAX_REVISIONS", "2"))


settings = Settings()

if __name__ == "__main__":
    print(PROJECT_ROOT)
    print(settings.llm_gen_model_groq)
    print(settings.llm_review_model_groq)

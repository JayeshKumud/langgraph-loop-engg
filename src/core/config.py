import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

@dataclass(frozen=True)
class Settings:
    LLM_MODEL: str = os.getenv("LLM_MODEL", "qwen/qwen3.6-27b")
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "50"))
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0"))
    LLM_REASONING_EFFORT: str = os.getenv("LLM_REASONING_EFFORT", "none")

    HUGGINGFACE_GOOGLE_LLM_MODEL: str = os.getenv("HUGGINGFACE_GOOGLE_LLM_MODEL","google/gemma-2-2b-it")
    HUGGINGFACE_GOOGLE_LLM_PROVIDER: str = os.getenv("HUGGINGFACE_GOOGLE_LLM_PROVIDER","featherless-ai")

    HUGGINGFACE_MISTRAL_LLM_MODEL: str = os.getenv("HUGGINGFACE_MISTRAL_LLM_MODEL", "mistralai/Mistral-7B-Instruct-v0.2")
    HUGGINGFACE_MISTRAL_LLM_PROVIDER: str = os.getenv("HUGGINGFACE_MISTRAL_LLM_PROVIDER", "featherless-ai")

    HUGGINGFACE_LLAMA_LLM_MODEL: str = os.getenv("HUGGINGFACE_LLAMA_LLM_MODEL", "meta-llama/Llama-3.1-8B-Instruct")
    HUGGINGFACE_LLAMA_LLM_PROVIDER: str = os.getenv("HUGGINGFACE_LLAMA_LLM_PROVIDER", "featherless-ai")

settings = Settings()
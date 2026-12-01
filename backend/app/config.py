"""Environment-backed settings for the API and summary agent."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent


def _split(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


@dataclass(frozen=True)
class Settings:
    
    artifacts_dir: Path = Path(os.getenv("ARTIFACTS_DIR", BACKEND_DIR / "artifacts"))

   
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-large-en-v1.5")

    query_instruction: str = os.getenv(
        "QUERY_INSTRUCTION", "Represent this sentence for searching relevant passages: "
    )

    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.50"))


    min_words: int = int(os.getenv("MIN_WORDS", "20"))          # Reject article text below this length.
    recommended_words: int = int(os.getenv("RECOMMENDED_WORDS", "200"))  # Warn when articles are shorter.

    # Allow the local origins used by Vite and Create React App.
    cors_origins: list[str] = field(
        default_factory=lambda: _split(
            os.getenv(
                "CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173,"
                "http://localhost:3000,http://127.0.0.1:3000",
            )
        )
    )

    # Settings for summary generation.
    hf_api_key: str | None = field(default_factory=lambda: os.getenv("HF_API_KEY") or None, repr=False)
    llm_model: str = os.getenv("LLM_MODEL", "Qwen/Qwen3-32B")
    agent_max_steps: int = int(os.getenv("AGENT_MAX_STEPS", "12"))
    agent_token_budget: int = int(os.getenv("AGENT_TOKEN_BUDGET", "40000"))

    @property
    def bundle_path(self) -> Path:
        return self.artifacts_dir / "model_bundle.joblib"

    @property
    def embeddings_path(self) -> Path:
        return self.artifacts_dir / "corpus_embeddings.npy"

    @property
    def corpus_path(self) -> Path:
        return self.artifacts_dir / "corpus.csv"


def get_settings() -> Settings:
    return Settings()

"""Encode article text as normalized BGE vectors."""
from __future__ import annotations

import threading
from typing import Protocol

import numpy as np


class Embedder(Protocol):
    def encode(self, texts: list[str]) -> np.ndarray:
        """Return one normalized float32 vector per input string."""


class BgeEmbedder:
    """Load and manage the Sentence Transformers encoder used by the API."""

    def __init__(self, model_name: str):
        # Keep the optional inference dependency out of modules that only need the protocol.
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self._model = SentenceTransformer(model_name)
        # Serialize access because model backends differ in their thread-safety.
        self._lock = threading.Lock()

    def encode(self, texts: list[str]) -> np.ndarray:
        with self._lock:
            vecs = self._model.encode(
                texts,
                batch_size=16,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
        return np.asarray(vecs, dtype="float32")

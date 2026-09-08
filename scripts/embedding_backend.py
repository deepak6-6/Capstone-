from __future__ import annotations

import hashlib
import re
from typing import Iterable, List, Optional

import numpy as np


TOKEN_RE = re.compile(r"[a-z0-9]+")


class HashingEmbedder:
    def __init__(self, dimension: int = 768, device: str = "cpu") -> None:
        self.dimension = dimension
        self.backend_name = "hashing"
        self.device = device

    def _token_features(self, text: str) -> Iterable[str]:
        lowered = text.lower()
        tokens = [match.group(0) for match in TOKEN_RE.finditer(lowered)]
        for token in tokens:
            yield f"tok:{token}"
        compact = re.sub(r"\s+", " ", lowered)
        for index in range(max(0, len(compact) - 2)):
            trigram = compact[index:index + 3]
            if trigram.strip():
                yield f"tri:{trigram}"

    def encode(
        self,
        texts: List[str],
        *,
        convert_to_numpy: bool = True,
        normalize_embeddings: bool = True,
        **_: object,
    ) -> np.ndarray:
        matrix = np.zeros((len(texts), self.dimension), dtype="float32")
        for row_index, text in enumerate(texts):
            for feature in self._token_features(text):
                digest = hashlib.md5(feature.encode("utf-8")).hexdigest()
                bucket = int(digest[:8], 16) % self.dimension
                matrix[row_index, bucket] += 1.0
            if normalize_embeddings:
                norm = np.linalg.norm(matrix[row_index])
                if norm > 0:
                    matrix[row_index] /= norm
        return matrix if convert_to_numpy else matrix.tolist()


def resolve_device(preferred_device: str = "auto") -> str:
    if preferred_device == "cpu":
        return "cpu"
    try:
        import torch

        if torch.cuda.is_available():
            return "cuda"
    except Exception:
        pass
    return "cpu"


def load_embedding_backend(
    preferred_backend: Optional[str] = None,
    dimension: Optional[int] = None,
    preferred_device: str = "auto",
):
    resolved_device = resolve_device(preferred_device)
    if preferred_backend == "hashing":
        return HashingEmbedder(dimension=dimension or 768, device=resolved_device)

    try:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("all-MiniLM-L6-v2", device=resolved_device, local_files_only=True)
        model.backend_name = "sentence-transformers"  # type: ignore[attr-defined]
        model.device_name = resolved_device  # type: ignore[attr-defined]
        return model
    except Exception:
        return HashingEmbedder(dimension=dimension or 768, device=resolved_device)

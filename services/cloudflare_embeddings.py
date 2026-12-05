"""Cloudflare Workers AI embeddings compatible with LangChain's embedding API."""

from __future__ import annotations

from typing import Sequence

import numpy as np
import requests
from langchain_core.embeddings import Embeddings

from config import Config


class CloudflareEmbeddings(Embeddings):
    """Generate BGE Base embeddings through the Cloudflare Workers AI REST API."""

    MODEL_NAME = "@cf/baai/bge-base-en-v1.5"
    DIMENSIONS = 768
    MAX_TEXT_CHARACTERS = 1200
    REQUEST_BATCH_SIZE = 32

    def __init__(self) -> None:
        if not Config.R2_ACCOUNT_ID:
            raise RuntimeError("R2_ACCOUNT_ID must be configured for Cloudflare AI")
        if not Config.CLOUDFLARE_API_TOKEN:
            raise RuntimeError("CLOUDFLARE_API_TOKEN must be configured")

        self.model_name = Config.CLOUDFLARE_EMBEDDING_MODEL or self.MODEL_NAME
        self.endpoint = (
            "https://api.cloudflare.com/client/v4/accounts/"
            f"{Config.R2_ACCOUNT_ID}/ai/run/{self.model_name}"
        )
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {Config.CLOUDFLARE_API_TOKEN}",
            "Content-Type": "application/json",
        })

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        pieces: list[str] = []
        owners: list[int] = []
        for owner, text in enumerate(texts):
            for piece in self._split_text(text):
                pieces.append(piece)
                owners.append(owner)

        vectors: list[list[float]] = []
        for start in range(0, len(pieces), self.REQUEST_BATCH_SIZE):
            batch = pieces[start:start + self.REQUEST_BATCH_SIZE]
            vectors.extend(self._request_embeddings(batch))

        combined: list[list[list[float]]] = [[] for _ in texts]
        for owner, vector in zip(owners, vectors):
            combined[owner].append(vector)

        # If an unusually long chunk had to be split, average its sub-vectors
        # so callers still receive exactly one embedding per input text.
        return [self._mean_vector(group) for group in combined]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]

    def _request_embeddings(self, texts: Sequence[str]) -> list[list[float]]:
        response = self.session.post(
            self.endpoint,
            # BAAI's SentenceTransformer checkpoint uses CLS pooling.
            # Keep it consistent with the vectors already stored in Pinecone.
            json={"text": list(texts), "pooling": "cls"},
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()

        if not payload.get("success", False):
            raise RuntimeError(f"Cloudflare embedding request failed: {payload.get('errors')}")

        result = payload.get("result") or {}
        vectors = result.get("data")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise RuntimeError("Cloudflare returned an unexpected embeddings response")

        for vector in vectors:
            if len(vector) != self.DIMENSIONS:
                raise RuntimeError(
                    f"Expected {self.DIMENSIONS}-dimension embeddings; got {len(vector)}"
                )

        return vectors

    @classmethod
    def _split_text(cls, text: str) -> list[str]:
        """Split long text conservatively to avoid the model's 512-token cap."""
        normalized = text.strip()
        if not normalized:
            return [" "]

        pieces: list[str] = []
        remaining = normalized
        while len(remaining) > cls.MAX_TEXT_CHARACTERS:
            split_at = remaining.rfind(" ", 0, cls.MAX_TEXT_CHARACTERS + 1)
            if split_at <= 0:
                split_at = cls.MAX_TEXT_CHARACTERS
            pieces.append(remaining[:split_at].strip())
            remaining = remaining[split_at:].strip()
        if remaining:
            pieces.append(remaining)
        return pieces

    @classmethod
    def _mean_vector(cls, vectors: list[list[float]]) -> list[float]:
        if not vectors:
            raise RuntimeError("Cannot create an embedding for empty input")
        vector = np.mean(np.asarray(vectors, dtype=np.float32), axis=0)
        norm = np.linalg.norm(vector)
        if norm:
            vector = vector / norm
        return vector.tolist()

import json
from pathlib import Path

from inspector_models.embedding import (
    EmbeddingResponse,
    EmbeddingSegment,
)


class MarengoLoader:
    """
    Converts a Marengo V2 JSON response into our domain model.
    """

    @staticmethod
    def load(path: Path) -> EmbeddingResponse:

        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)

        segments = []

        for index, item in enumerate(raw["data"], start=1):
            segments.append(
                EmbeddingSegment(
                    segment_index=index,
                    start_sec=item["start_sec"],
                    end_sec=item["end_sec"],
                    embedding_scope=item["embedding_scope"],
                    embedding_option=item["embedding_option"],
                    embedding=item["embedding"],
                )
            )

        return EmbeddingResponse(embeddings=segments)

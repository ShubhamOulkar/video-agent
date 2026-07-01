from pydantic import BaseModel, ConfigDict, computed_field


class EmbeddingSegment(BaseModel):
    model_config = ConfigDict(extra="allow")

    segment_index: int

    start_sec: float
    end_sec: float

    embedding_scope: str
    embedding_option: str

    embedding: list[float]

    @computed_field
    @property
    def duration_sec(self) -> float:
        return round(self.end_sec - self.start_sec, 3)

    @computed_field
    @property
    def embedding_dimension(self) -> int:
        return len(self.embedding)


class EmbeddingResponse(BaseModel):
    embeddings: list[EmbeddingSegment]

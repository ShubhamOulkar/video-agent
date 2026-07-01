from pydantic import BaseModel, computed_field


class ValidationResult(BaseModel):
    is_valid: bool
    errors: list[str]
    warnings: list[str]


class DurationStatistics(BaseModel):
    minimum: float
    maximum: float
    average: float
    median: float
    total: float


class EmbeddingStatistics(BaseModel):
    dimension: int
    unique_dimensions: list[int]


class SegmentInfo(BaseModel):
    index: int
    start_sec: float
    end_sec: float
    duration_sec: float

    @computed_field
    @property
    def midpoint_sec(self) -> float:
        return round((self.start_sec + self.end_sec) / 2, 2)


class VideoStatistics(BaseModel):
    total_segments: int
    duration: DurationStatistics
    embeddings: EmbeddingStatistics
    segments: list[SegmentInfo]

    def print(self) -> None:
        print("\n===== VIDEO STATISTICS =====")

        print(f"Segments           : {self.total_segments}")
        print(f"Embedding Dimension: {self.embeddings.dimension}")
        print(f"Unique Dimensions  : {self.embeddings.unique_dimensions}")

        print("\n----- Duration -----")

        print(f"Minimum : {self.duration.minimum:.2f}s")
        print(f"Maximum : {self.duration.maximum:.2f}s")
        print(f"Average : {self.duration.average:.2f}s")
        print(f"Median  : {self.duration.median:.2f}s")
        print(f"Total   : {self.duration.total:.2f}s")

        print("\n===== SEGMENT TIMELINE =====")

        for segment in self.segments:
            print(
                f"{segment.index:02} | "
                f"{segment.start_sec:6.2f}s -> "
                f"{segment.end_sec:6.2f}s | "
                f"{segment.duration_sec:5.2f}s"
            )

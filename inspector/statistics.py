from statistics import mean, median
from inspector_models.embedding import EmbeddingResponse
from inspector_models.statistics import (
    DurationStatistics,
    EmbeddingStatistics,
    VideoStatistics,
    SegmentInfo,
)


class StatisticsEngine:
    """
    Computes statistics for an embedding response.
    """

    @staticmethod
    def compute(response: EmbeddingResponse) -> VideoStatistics:

        durations = [segment.duration_sec for segment in response.embeddings]

        dimensions = [segment.embedding_dimension for segment in response.embeddings]

        duration_statistics = DurationStatistics(
            minimum=min(durations),
            maximum=max(durations),
            average=round(mean(durations), 3),
            median=round(median(durations), 3),
            total=round(sum(durations), 3),
        )

        embedding_statistics = EmbeddingStatistics(
            dimension=dimensions[0],
            unique_dimensions=sorted(set(dimensions)),
        )

        segments = [
            SegmentInfo(
                index=segment.segment_index,
                start_sec=segment.start_sec,
                end_sec=segment.end_sec,
                duration_sec=segment.duration_sec,
            )
            for segment in response.embeddings
        ]

        return VideoStatistics(
            total_segments=len(response.embeddings),
            duration=duration_statistics,
            embeddings=embedding_statistics,
            segments=segments,
        )

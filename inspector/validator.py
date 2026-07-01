import math
from typing import Any
from inspector_models.statistics import ValidationResult


class EmbeddingValidator:
    """
    Validates embedding data before it is ingested into Pinecone.
    """

    @staticmethod
    def validate(response: Any) -> ValidationResult:

        errors: list[str] = []
        warnings: list[str] = []

        embeddings = response.embeddings

        if not embeddings:
            errors.append("No embeddings found.")
            return ValidationResult(
                is_valid=False,
                errors=errors,
                warnings=warnings,
            )

        # -------------------------------------------------------
        # Check 1 : First segment starts at 0 seconds
        # -------------------------------------------------------

        if embeddings[0].start_sec != 0:
            errors.append(
                f"First segment starts at {embeddings[0].start_sec:.2f}s instead of 0.00s."
            )

        # -------------------------------------------------------
        # Check 2 : Every embedding has the same dimension
        # -------------------------------------------------------

        expected_dimension = embeddings[0].embedding_dimension

        for segment in embeddings:
            if segment.embedding_dimension != expected_dimension:
                errors.append(
                    f"Segment {segment.segment_index} has dimension "
                    f"{segment.embedding_dimension}. Expected {expected_dimension}."
                )

        # -------------------------------------------------------
        # Check 3 : Empty embedding
        # -------------------------------------------------------

        for segment in embeddings:
            if not segment.embedding:
                errors.append(
                    f"Segment {segment.segment_index} has an empty embedding."
                )

        # -------------------------------------------------------
        # Check 4 : NaN / Infinity
        # -------------------------------------------------------

        for segment in embeddings:
            for value in segment.embedding:
                if math.isnan(value):
                    errors.append(f"Segment {segment.segment_index} contains NaN.")
                    break

                if math.isinf(value):
                    errors.append(f"Segment {segment.segment_index} contains Infinity.")
                    break

        # -------------------------------------------------------
        # Check 5 : Timeline continuity
        # -------------------------------------------------------

        # for previous, current in zip(embeddings, embeddings[1:]):
        #     if current.start_sec < previous.end_sec:
        #         errors.append(
        #             f"Overlap detected between segment "
        #             f"{previous.segment_index} and {current.segment_index}."
        #         )

        #     elif current.start_sec > previous.end_sec:
        #         warnings.append(
        #             f"Gap detected between segment "
        #             f"{previous.segment_index} and {current.segment_index}."
        #         )

        # -------------------------------------------------------
        # Check 6 : Valid timestamps
        # -------------------------------------------------------

        for segment in embeddings:
            if segment.end_sec <= segment.start_sec:
                errors.append(
                    f"Segment {segment.segment_index} has invalid timestamps."
                )

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
        )

from pathlib import Path


class ContextBuilder:
    """
    Builds video context from Pinecone search results.

    Responsibilities:
    - Merge overlapping timestamps
    - Attach video path
    - Return context for downstream LLMs
    """

    @staticmethod
    def build(
        search_results,
        video_dir: Path,
    ) -> dict:

        segments = []

        # ---------------------------------------
        # Collect segments from Pinecone matches
        # ---------------------------------------

        for match in search_results.matches:
            metadata = match.metadata or {}

            segments.append(
                {
                    "start_sec": float(metadata["start_sec"]),
                    "end_sec": float(metadata["end_sec"]),
                    "score": float(match.score),
                    "video_id": metadata["video_id"],
                    "file_name": metadata["file_name"],
                }
            )

        if not segments:
            return {
                "video_path": None,
                "segments": [],
            }

        # ---------------------------------------
        # Sort by timestamp
        # ---------------------------------------

        segments.sort(key=lambda x: x["start_sec"])

        # ---------------------------------------
        # Merge overlapping segments
        # ---------------------------------------

        merged = [segments[0]]

        for current in segments[1:]:
            previous = merged[-1]

            if current["start_sec"] <= previous["end_sec"]:
                previous["end_sec"] = max(
                    previous["end_sec"],
                    current["end_sec"],
                )

                previous["score"] = max(
                    previous["score"],
                    current["score"],
                )

            else:
                merged.append(current)

        # ---------------------------------------
        # Build video path
        # ---------------------------------------

        video_path = video_dir / merged[0]["file_name"]

        return {
            "video_path": video_path,
            "segments": merged,
        }

from pathlib import Path
from pinecone import Pinecone, ServerlessSpec
import config
from inspector_models.embedding import EmbeddingResponse


class PineconeService:
    """
    Handles Pinecone connection and vector ingestion.
    """

    def __init__(self):
        self.client = Pinecone(
            api_key=config.PINECONE_API_KEY,
        )

        self.index = None

    def ensure_index(self) -> None:
        """
        Create the index if it does not already exist.
        """

        existing_indexes = [index["name"] for index in self.client.list_indexes()]

        if config.PINECONE_INDEX_NAME in existing_indexes:
            print(f"Index '{config.PINECONE_INDEX_NAME}' already exists.")

        else:
            print(f"Creating index '{config.PINECONE_INDEX_NAME}'...")

            self.client.create_index(
                name=config.PINECONE_INDEX_NAME,
                dimension=config.PINECONE_DIMENSION,
                metric=config.PINECONE_METRIC,
                spec=ServerlessSpec(
                    cloud=config.PINECONE_CLOUD,
                    region=config.PINECONE_REGION,
                ),
            )

            print("Index created successfully.")

        self.index = self.client.Index(config.PINECONE_INDEX_NAME)

    def upsert_embeddings(
        self,
        video_path: Path,
        response: EmbeddingResponse,
    ) -> None:
        """
        Upload Marengo embeddings into Pinecone.
        """

        if self.index is None:
            raise RuntimeError("Index is not initialized. Call ensure_index() first.")

        video_id = self._create_video_id(video_path)

        vectors = []

        for segment in response.embeddings:
            vector_id = f"{video_id}_{segment.segment_index:04d}"

            vectors.append(
                {
                    "id": vector_id,
                    "values": segment.embedding,
                    "metadata": {
                        "video_id": video_id,
                        "file_name": video_path.name,
                        "segment_index": segment.segment_index,
                        "start_sec": segment.start_sec,
                        "end_sec": segment.end_sec,
                        "duration_sec": segment.duration_sec,
                        "embedding_scope": segment.embedding_scope,
                        "embedding_option": segment.embedding_option,
                    },
                }
            )

        print(f"Uploading {len(vectors)} vectors...")

        self.index.upsert(vectors=vectors)

        print(
            "Upload completed successfully. Immediately asking to Pinecone for stats......."
        )

        stats = self.index.describe_index_stats()

        print("========== PINECONE STATS =======")

        print(stats)

    @staticmethod
    def _create_video_id(video_path: Path) -> str:
        """
        Convert filename into a stable video identifier.

        Example:
            My Vacation.mp4
                ↓
            my_vacation
        """

        name = video_path.stem.lower()

        name = "_".join(name.split())

        return name

    def query(
        self,
        embedding: list[float],
        top_k: int,
        embedding_option: str,
    ):
        """
        Search for the nearest video segments.
        """

        index = self.client.Index(config.PINECONE_INDEX_NAME)

        response = index.query(
            vector=embedding,
            top_k=top_k,
            include_metadata=True,
            filter={"embedding_option": embedding_option},
        )

        return response

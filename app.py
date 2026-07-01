from config import VIDEOS_DIR, OUTPUT_DIR, VIDEO_TO_EMBED
from inspector.loader import MarengoLoader
from inspector.statistics import StatisticsEngine
from inspector.validator import EmbeddingValidator
from services.marengo import MarengoService
from services.pinecone import PineconeService

from services.retrieval import RetrievalService


def app():

    retrieval = RetrievalService()

    results = retrieval.search(
        query="A dog is rescuing a man from drowning.",
        top_k=5,
    )

    print("\n========== SEARCH RESULTS ==========\n")

    for rank, match in enumerate(results.matches, start=1):

        metadata = match.metadata

        if metadata is None:
            continue

        print(f"\nRank      : {rank}")
        print(f"Score     : {match.score:.4f}")
        print(f"Video ID  : {metadata['video_id']}")
        print(f"File      : {metadata['file_name']}")
        print(f"Segment   : {metadata['segment_index']}")
        print(
            f"Time      : "
            f"{metadata['start_sec']:.2f}s"
            f" → "
            f"{metadata['end_sec']:.2f}s"
        )
        print(f"Duration  : {metadata['duration_sec']:.2f}s")


# def app():

#     video_path = VIDEOS_DIR / VIDEO_TO_EMBED

#     output_path = OUTPUT_DIR / f"{VIDEO_TO_EMBED}_embedding_response.json"

#     # ---------------------------------------------------------
#     # Marengo
#     # ---------------------------------------------------------

#     marengo = MarengoService()

#     response = marengo.embed_video(video_path)

#     # save marengo response
#     marengo.save_raw_response(response, output_path)

#     # --------------------------------------------------------
#     # load marengo response
#     # ---------------------------------------------------------

#     marengo_data = MarengoLoader.load(output_path)

#     # ---------------------------------------------------------
#     # Statistics
#     # ---------------------------------------------------------

#     statistics = StatisticsEngine.compute(marengo_data)

#     print(statistics.print())

#     # ---------------------------------------------------------
#     # Validation
#     # ---------------------------------------------------------

#     validation = EmbeddingValidator.validate(marengo_data)

#     if not validation.is_valid:
#         raise RuntimeError("\n".join(validation.errors))

#     print("✓ Validation passed")

#     # ---------------------------------------------------------
#     # Pinecone
#     # ---------------------------------------------------------

#     pinecone = PineconeService()

#     pinecone.ensure_index()

#     pinecone.upsert_embeddings(
#         video_path=video_path,
#         response=marengo_data,
#     )

#     print("\n✓ End-to-end pipeline completed successfully.")


if __name__ == "__main__":
    app()

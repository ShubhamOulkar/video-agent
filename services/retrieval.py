from services.marengo import MarengoService
from services.pinecone import PineconeService


class RetrievalService:
    """
    Retrieves the most relevant video segments for a text query.
    """

    def __init__(self) -> None:
        self.marengo = MarengoService()
        self.pinecone = PineconeService()

    def search(
        self,
        query: str,
        top_k: int,
        embedding_option: str,
    ):
        """
        Search Pinecone using a Marengo text embedding.
        """

        print(f"Searching for: {query}")

        # --------------------------------------------------
        # Embed the text query
        # --------------------------------------------------

        query_embedding = self.marengo.embed_text(query)

        # --------------------------------------------------
        # Search Pinecone
        # --------------------------------------------------

        results = self.pinecone.query(
            embedding=query_embedding, top_k=top_k, embedding_option=embedding_option
        )

        return results

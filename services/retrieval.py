from services.marengo import MarengoService
from services.pinecone import PineconeService
from context.context_builder import ContextBuilder
from config import PINECONE_TOP_K

class RetrievalService:
    """
    Retrieves the most relevant video segments for a text query.
    """

    def __init__(self) -> None:
        self.marengo = MarengoService()
        self.pinecone = PineconeService()
        self.context = ContextBuilder()

    def search(
        self,
        query: str,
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
            embedding=query_embedding, top_k=PINECONE_TOP_K, embedding_option="audio"
        )

        context = self.context.build(results)

        print("Context for gemini:", context)

        return context

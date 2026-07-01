from pydantic_ai import RunContext
from .agent_deps import VideoAgentDependencies

def register_tools(agent):
    """
    Register tools used by the Video Agent.
    """

    @agent.tool
    def retrieve_segments(
        ctx: RunContext[VideoAgentDependencies],
        query: str,
    ):
        """
        Search the uploaded video for information related to the user's question.

        Returns the most relevant video segments together with timestamps
        and retrieval context needed to answer the user's question.
        """

        return ctx.deps.retrieval.search(
            query=query,
        )

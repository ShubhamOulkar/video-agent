import asyncio
from config import VIDEOS_DIR
from agent.video_agent import VideoAgent
from agent.agent_deps import VideoAgentDependencies
from services.retrieval import RetrievalService


async def main():

    video_agent = VideoAgent()

    uploaded_video = await video_agent.upload_video(
        VIDEOS_DIR / "heartofbeast.mp4"
    )

    deps = VideoAgentDependencies(
        retrieval=RetrievalService(),
    )

    result = await video_agent.run(
        [
            "Where does the man say 'good boy'?",
            uploaded_video,
        ],
        deps=deps,
    )

    print(result.output)


if __name__ == "__main__":
    asyncio.run(main())
from pathlib import Path
import asyncio
from google.genai.types import HarmBlockThreshold, HarmCategory, UploadFileConfigDict

from pydantic_ai import Agent, AgentRunResult, UploadedFile
from pydantic_ai.models.google import GoogleModel, GoogleModelSettings
from pydantic_ai.providers.google import GoogleProvider

from config import GOOGLE_API_KEY, GEMINI_MODEL
from prompts.system_prompt import SYSTEM_PROMPT
from .tools import register_tools
from .agent_deps import VideoAgentDependencies


class VideoAgent:
    """
    Wrapper around the PydanticAI Video Agent.

    Responsibilities
    ----------------
    - Create the Google provider
    - Create the Gemini model
    - Create the PydanticAI Agent
    - Upload videos to Gemini
    - Execute the agent
    """

    def __init__(self) -> None:

        # -------------------------------------------------
        # Google Provider
        # -------------------------------------------------

        self.provider = GoogleProvider(
            api_key=GOOGLE_API_KEY,
        )

        # -------------------------------------------------
        # Gemini Model
        # -------------------------------------------------

        self.model = GoogleModel(
            GEMINI_MODEL,
            provider=self.provider,
        )

        # -------------------------------------------------
        # Model Settings
        # -------------------------------------------------

        settings = GoogleModelSettings(
            temperature=0.2,
            max_tokens=1024,
            top_k=3,
            google_safety_settings=[
                {
                    "category": HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    "threshold": HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
                }
            ],
        )

        # -------------------------------------------------
        # Agent
        # -------------------------------------------------

        self._agent = Agent(
            model=self.model,
            name="video_agent",
            system_prompt=SYSTEM_PROMPT,
            model_settings=settings,
            deps_type=VideoAgentDependencies,
        )

        register_tools(self._agent)

    @property
    def instance(self) -> Agent[VideoAgentDependencies, str]:
        """
        Return the underlying PydanticAI agent.
        """
        return self._agent

    async def upload_video(self, video_path: Path) -> UploadedFile:
        print(f"Uploading {video_path.name} to Gemini...")

        uploaded = await self.provider.client.aio.files.upload(
            file=video_path,
            config=UploadFileConfigDict(
                mime_type="video/mp4",
            ),
        )

        print("Upload complete.")

        assert uploaded.uri is not None

        assert uploaded.name is not None

        while True:
            file = await self.provider.client.aio.files.get(
                name=uploaded.name,
            )

            print(file.state)

            if file.state == "ACTIVE":
                break

            if file.state == "FAILED":
                raise RuntimeError("Video processing failed.")

            await asyncio.sleep(2)

        return UploadedFile(
            file_id=uploaded.uri,
            media_type=uploaded.mime_type,
            provider_name="google",
        )

    async def run(self, user_prompt, **kwargs):
        """
        Run the Video Agent.

        user_prompt can be either:
        - str
        - list[str | UploadedFile | ImageUrl | VideoUrl | ...]
        """

        return await self._agent.run(
            user_prompt=user_prompt,
            **kwargs,
        )

    def run_sync(self, user_prompt, **kwargs) -> AgentRunResult[str]:
        """
        Synchronous helper for text-only use cases.
        """

        return self._agent.run_sync(
            user_prompt=user_prompt,
            **kwargs,
        )
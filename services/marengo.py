import json
from pathlib import Path
import config

from twelvelabs import (
    TwelveLabs,
    VideoInputRequest,
    MediaSource,
    VideoSegmentation_Dynamic,
    VideoSegmentationDynamicDynamic,
    Asset,
    AssetDetail,
    EmbeddingSuccessResponse,
    TextInputRequest,
)

from config import TWELVELABS_API_KEY


class MarengoService:
    """
    Wrapper around the TwelveLabs Marengo V2 API.

    This class hides all SDK-specific code from the rest of the project.
    """

    def __init__(self) -> None:
        self.client = TwelveLabs(api_key=TWELVELABS_API_KEY)

    def upload_asset(self, video_path: Path) -> Asset:
        """
        Upload local video as an asset.
        """

        print(f"Uploading video {video_path}")

        asset = self.client.assets.create(
            method="direct",
            file=open(video_path, "rb"),
        )

        print(f"Asset ID : {asset.id}")

        return asset

    def wait_until_ready(self, asset: Asset) -> AssetDetail:
        """
        Wait until asset preprocessing completes.
        """

        print("Waiting for asset processing...")

        while True:
            asset_check = self.client.assets.retrieve(asset_id=asset.id)  # type: ignore

            print(f"Status : {asset_check.status}")

            if asset_check.status == "ready":
                print("Asset is ready.\n")
                return asset_check

            if asset_check.status == "failed":
                raise RuntimeError("Asset processing failed.")

            import time

            time.sleep(3)

    def create_embeddings(self, asset: Asset) -> EmbeddingSuccessResponse:
        """
        Generate embeddings using Marengo V2 Sync API.
        """

        print("Generating embeddings...")

        video_request: VideoInputRequest = VideoInputRequest(
            media_source=MediaSource(asset_id=asset.id),
            embedding_option=[
                "visual",
                "audio",
                "transcription",
            ],
            embedding_scope=[
                "clip",
            ],
            embedding_type=[
                "separate_embedding",
            ],
            segmentation=VideoSegmentation_Dynamic(
                dynamic=VideoSegmentationDynamicDynamic(
                    min_duration_sec=3,
                )
            ),
        )

        response = self.client.embed.v_2.create(
            input_type="video", model_name=config.MARENGO_MODEL, video=video_request
        )

        print("Embedding generation completed.\n")

        return response

    def save_raw_response(
        self,
        response: EmbeddingSuccessResponse,
        output_path: Path,
    ):
        """
        Save the complete API response.

        This is our ground truth.
        """

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(
                response.model_dump(),
                f,
                indent=2,
                ensure_ascii=False,
            )

        print(f"Saved response to {output_path}")

    def embed_video(self, video_path: Path):
        asset = self.upload_asset(video_path)

        self.wait_until_ready(asset)

        response = self.create_embeddings(asset)

        return response

    def embed_text(self, text: str) -> list[float]:
        """
        Generate a Marengo embedding for a text query.

        The returned embedding is compatible with Marengo video embeddings
        stored in Pinecone.
        """

        print(f"Embedding query: {text}")

        response = self.client.embed.v_2.create(
            input_type="text",
            model_name=config.MARENGO_MODEL,
            text=TextInputRequest(
                input_text=text,
            ),
        )

        print("Text embedding generated.\n")

        return response.data[0].embedding

from pathlib import Path

import os

from dotenv import load_dotenv

load_dotenv()

TWELVELABS_API_KEY = os.environ["TL_API_KEY"]
PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]

PROJECT_ROOT = Path(__file__).parent

VIDEOS_DIR = PROJECT_ROOT / "data" / "videos"
OUTPUT_DIR = PROJECT_ROOT / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

VIDEO_TO_EMBED = "welcometoindia.mp4"

MARENGO_MODEL="marengo3.0"

PINECONE_INDEX_NAME = "video-agent"
PINECONE_DIMENSION = 512
PINECONE_METRIC = "cosine"

PINECONE_CLOUD = "aws"
PINECONE_REGION = "us-east-1"

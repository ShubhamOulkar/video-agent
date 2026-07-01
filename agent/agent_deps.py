from dataclasses import dataclass
from services.retrieval import RetrievalService
from pathlib import Path

@dataclass
class VideoAgentDependencies:
    retrieval: RetrievalService
    


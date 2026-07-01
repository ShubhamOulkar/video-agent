# Video Agent Pipeline

The Video Agent combines **TwelveLabs Marengo V2**, **Pinecone**, **Gemini**, and **PydanticAI** to answer natural-language questions about videos.

The project separates **retrieval** from **reasoning**.

---

# High-Level Architecture

```
                    ┌──────────────────────────────┐
                    │      MP4 Video File          │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                     TwelveLabs Marengo V2
               (Video Embedding Generation)
                                   │
             ┌─────────────────────┼─────────────────────┐
             │                     │                     │
             ▼                     ▼                     ▼
      Visual Embedding      Audio Embedding     Transcript Embedding
             │                     │                     │
             └─────────────────────┼─────────────────────┘
                                   │
                                   ▼
                            Pinecone Index
                     (Three Independent Indexes)
```

---

# Offline Indexing Pipeline

This stage runs once for every video.

```
Video
   │
   ▼
Upload to Marengo
   │
   ▼
Generate Embeddings
   │
   ├── Visual
   ├── Audio
   └── Transcription
   │
   ▼
Each segment receives

• start_sec
• end_sec
• video_id
• file_name
• embedding vector

   │
   ▼
Store in Pinecone
```

Each embedding modality is stored independently.

Example:

```
Visual Index
────────────
segment_001
segment_002
segment_003

Audio Index
───────────
segment_001
segment_002
segment_003

Transcript Index
────────────────
segment_001
segment_002
segment_003
```

Each vector stores metadata such as

```
{
    video_id,
    file_name,
    start_sec,
    end_sec
}
```

---

# Query Pipeline

When a user asks a question:

```
User
 │
 ▼
"What happens when the man hangs from the tree?"
 │
 ▼
Video Agent
 │
 ▼
retrieve_segments()
 │
 ▼
Retrieval Service
 │
 ├── Marengo Text Embedding
 │
 └── Pinecone Search
        │
        ▼
Top-K Relevant Segments
```

Example:

```
Segment A
82.0 → 93.2

Segment B
93.2 → 106.1
```

---

# Context Builder

The Context Builder converts Pinecone search results into a clean retrieval context.

Responsibilities:

* Merge overlapping timestamps
* Remove duplicate segments
* Sort chronologically
* Build the final retrieval context

Example:

```
Input

82 → 93
93 → 106
106 → 113

↓

Merged

82 → 113
```

Output:

```
{
    segments:
    [
        {
            start_sec: 82,
            end_sec: 113
        }
    ]
}
```

---

# Gemini Analysis (TO verify timestamps)

The entire uploaded video is available to Gemini through the Files API.

The retrieval context tells Gemini **where to look** inside the video.

Example context:

```
Relevant segments

82s → 113s
```

Gemini analyzes only those timestamps while answering the user's question.

This significantly reduces hallucinations because the model is instructed to ground every answer in the retrieved evidence.

---


# Retrieval Tool

The Video Agent currently exposes one tool.

```
retrieve_segments(query)
```

The tool

* embeds the user's query,
* searches Pinecone,
* builds retrieval context,
* returns merged timestamps.

Gemini then performs reasoning using the uploaded video together with the retrieved timestamps.

---

# Current Retrieval Strategy

The project currently searches one embedding modality at a time.

Supported modes:

* visual
* audio
* transcription

The embedding mode is selected before retrieval.

Future versions will support hybrid retrieval by combining results from multiple modalities.

---

# Design Philosophy

The project intentionally separates retrieval and reasoning.

Marengo is responsible for:

* semantic video retrieval
* timestamp localization

Gemini is responsible for:

* understanding the retrieved scene
* reasoning
* answering questions
* describing actions
* interpreting dialogue
* combining evidence across timestamps

This separation allows each model to specialize in what it does best.

---

# Current Pipeline Summary

```
MP4
 │
 ▼
Marengo
 │
 ├── Visual Embeddings
 ├── Audio Embeddings
 └── Transcript Embeddings
 │
 ▼
Pinecone
 │
 ▼
User Question
 │
 ▼
Marengo Text Embedding
 │
 ▼
Pinecone Search
 │
 ▼
Context Builder
 │
 ▼
Merged Retrieval Context
 │
 ▼
Gemini
(Video + Retrieved Timestamps)
 │
 ▼
Grounded Answer
```

---

# Future Improvements

* Multi-modal retrieval (visual + audio + transcript fusion)
* Cross-modal reranking
* Automatic transcript metadata storage
* Temporal reasoning across distant segments
* Multi-video search
* Graph-based relationship storage using Neo4j
* Agent memory for conversational video understanding



```
uv run app.py

Uploading heartofbeast.mp4 to Gemini...
Upload complete.
FileState.PROCESSING
FileState.PROCESSING
FileState.ACTIVE
Searching for: man says 'good boy'
Embedding query: man says 'good boy'
Text embedding generated.

Context for gemini: {'segments': [{'start_sec': 0.0, 'end_sec': 3.0, 'score': 0.0281763077, 'video_id': 'heartofbeast', 'file_name': 'heartofbeast.mp4'}, {'start_sec': 9.0, 'end_sec': 14.0, 'score': 0.0316534042, 'video_id': 'heartofbeast', 'file_name': 'heartofbeast.mp4'}, {'start_sec': 28.5, 'end_sec': 32.6, 'score': 0.0309920311, 'video_id': 'heartofbeast', 'file_name': 'heartofbeast.mp4'}]}

Response -> The man says "good boy" at the very beginning of the video, at approximately 0:01.
```
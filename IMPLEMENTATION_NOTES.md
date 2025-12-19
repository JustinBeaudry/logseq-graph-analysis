# Implementation Notes for Logseq Graph Intelligence

## Architecture Overview

This plugin utilizes a **Split-Stack Architecture**:
1.  **Frontend (Plugin)**: Standard Logseq plugin (Svelte + TypeScript) that handles UI and user interactions.
2.  **Backend (Sidecar)**: A Python FastAPI server that performs heavy computation, graph analysis, and AI inference.

## Getting Started

### 1. Running the Backend
The Python sidecar must be running for the "Intelligence" features to work.

```bash
cd backend
uv sync
uv run uvicorn main:app --reload
```

The backend runs on `http://localhost:8000`.

### 2. Running the Frontend
Follow standard Logseq plugin development steps:

```bash
cd frontend
yarn install
yarn build
```
Load the `frontend` folder as an unpacked plugin in Logseq.

## Swapping Mocks for Real Models

The current implementation uses mocks in `backend/intelligence.py` to simulate AI behavior without requiring GPUs. To enable real intelligence:

### 1. Vector Embeddings (Semantic Search)
Replace `MockEmbedder` with a localized HuggingFace model.
**Recommendation**: `sentence-transformers/all-MiniLM-L6-v2`

```python
# backend/intelligence.py
from sentence_transformers import SentenceTransformer

class RealEmbedder(BaseEmbedder):
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def embed(self, text: str) -> List[float]:
        return self.model.encode(text).tolist()
```

### 2. Graph Neural Networks (Link Prediction)
Replace `MockLinkPredictor` with a GraphSAGE model using PyTorch Geometric.
You will need to:
1.  Convert the NetworkX graph to a PyG `Data` object.
2.  Train a Link Prediction model (using negative sampling).
3.  In `predict_links`, run inference to find high-probability edges that don't exist yet.

### 3. LLM Integration (Ollama)
Replace `MockLLM` with an Ollama client. Ensure Ollama is running locally (`ollama serve`).

```python
# backend/intelligence.py
import httpx

class OllamaLLM(BaseLLM):
    def generate(self, prompt: str) -> str:
        # Call Ollama API
        pass
```

## Data Ingestion
The `LogseqParser` in `backend/ingestion.py` currently handles:
- Page creation
- Block creation (if `id::` property exists)
- Reference links (`[[...]]`)
- Hierarchy (Page -> Block)

**Future Improvements**:
- Handle file-level properties (tags, alias).
- Parse advanced queries.
- Support Journals date parsing.

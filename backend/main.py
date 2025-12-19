from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import networkx as nx
from ingestion import LogseqParser
from intelligence import MockLinkPredictor, MockLLM

app = FastAPI(title="Logseq Graph Intelligence")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global State (In-Memory for now)
graph_state = {
    "graph": None,  # NetworkX Graph
    "parser": LogseqParser()
}

intelligence_state = {
    "link_predictor": MockLinkPredictor(),
    "llm": MockLLM()
}

# --- Pydantic Models ---

class IngestRequest(BaseModel):
    graph_path: str

class IngestResponse(BaseModel):
    message: str
    stats: Dict[str, int]

class PredictRequest(BaseModel):
    node_id: str

class PredictResponse(BaseModel):
    suggestions: List[Dict[str, Any]]

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str

# --- Endpoints ---

@app.get("/")
async def root():
    return {"message": "Logseq Graph Intelligence Backend"}

@app.post("/ingest", response_model=IngestResponse)
async def ingest_graph(request: IngestRequest):
    try:
        # In a real app, this should run in a background task
        graph = graph_state["parser"].parse_graph(request.graph_path)
        graph_state["graph"] = graph
        stats = graph_state["parser"].get_stats()
        return {"message": "Graph ingested successfully", "stats": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict", response_model=PredictResponse)
async def predict_links(request: PredictRequest):
    if graph_state["graph"] is None:
        raise HTTPException(status_code=400, detail="Graph not ingested yet")

    suggestions = intelligence_state["link_predictor"].predict_links(graph_state["graph"], request.node_id)
    return {"suggestions": suggestions}

@app.post("/query", response_model=QueryResponse)
async def query_llm(request: QueryRequest):
    answer = intelligence_state["llm"].generate(request.query)
    return {"answer": answer}

import os
from pathlib import Path
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from models import IngestResponse, QueryRequest, QueryResponse
from chunking import read_any, split_text
from rag import add_chunks, search
from prompts import build_prompt
from utils import chat_completion

# Directory where uploaded source files are stored
DATA_DIR = Path("/app/data/sources")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Create FastAPI app
app = FastAPI(title="Local RAG API", version="1.1.0")

# Allow cross‑origin requests (useful for local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the simple web UI from the static directory
app.mount("/ui", StaticFiles(directory="static", html=True), name="ui")

@app.get("/")
def root():
    """Redirect to the UI."""
    return RedirectResponse(url="/ui/")

@app.get("/health")
def health():
    """Simple health check."""
    return {"status": "ok"}

@app.post("/ingest", response_model=IngestResponse)
async def ingest(files: list[UploadFile] = File(...)):
    """Ingest one or more uploaded files and index them."""
    saved = []
    all_chunks: list[str] = []
    metadatas: list[dict] = []
    for uf in files:
        # Save the file to disk
        dest = DATA_DIR / uf.filename
        content = await uf.read()
        dest.write_bytes(content)
        saved.append(uf.filename)

        # Read and chunk the contents
        text = read_any(dest)
        chunks = split_text(text)
        all_chunks.extend(chunks)
        metadatas.extend([{"source": uf.filename}] * len(chunks))

    total = add_chunks(all_chunks, metadatas)
    return IngestResponse(total_chunks=total, files=saved)

@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    """Answer a question using RAG on the indexed documents."""
    contexts = search(req.question, k=req.k)
    prompt = build_prompt(req.question, contexts)
    answer = chat_completion(prompt)
    return QueryResponse(answer=answer, contexts=contexts)
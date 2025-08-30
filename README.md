# Local RAG (Ollama + FastAPI + Persistent Chroma)

This project provides a fully local Retrieval Augmented Generation (RAG) stack that runs
entirely on your own machine.  It uses **Ollama** for a local LLM and embedding
models, **FastAPI** for the web/API server and a minimal front‑end, and an
in‑process **Chroma** vector database that stores its data on disk.  You
control the models and the data – nothing ever leaves your computer.

## Features

* Upload and index PDF, Markdown, HTML or plain text documents via a simple web interface.
* Ask questions in natural language; the API will retrieve the most relevant chunks
  from your indexed documents, build a prompt and query a local LLM for the answer.
* Supports any Ollama model; the default uses **Qwen2.5‑3B** for generation and
  **nomic‑embed‑text** for embeddings.
* Persistent Chroma stores your embeddings in `data/chroma` without running a
  separate Chroma server.

## Quick start

1. Install **Docker Desktop** (Linux, macOS or Windows with WSL 2).

2. Clone this repository and copy the example environment file:

   ```bash
   cp .env.example .env
   ```

3. Start the Ollama service (this will also download the Ollama image if
   necessary):

   ```bash
   docker compose up -d ollama
   ```

4. Pull the required models inside the Ollama container (only needed once):

   ```bash
   docker exec -it ollama ollama pull qwen2.5:3b-instruct
   docker exec -it ollama ollama pull nomic-embed-text
   ```

   You can substitute any other models available in your local Ollama.  Be sure to
   update `LLM_MODEL` and `EMBED_MODEL` in `.env` accordingly.

5. Start the API server (this also builds the Docker image on first run):

   ```bash
   docker compose up -d api
   ```

6. Open your browser to <http://localhost:8000/ui/> to upload documents and
   ask questions.

## Usage tips

* Place your files under `data/sources/` or upload them via the UI.  On
  indexing, the system splits your documents into overlapping chunks,
  generates embeddings via the local Ollama API and stores them in the
  Chroma database under `data/chroma/`.

* When asking a question, the API retrieves the `k` most similar chunks,
  constructs a concise prompt and queries the LLM.  If the answer cannot be
  derived from the retrieved context, the model is instructed to reply
  succinctly that it does not know.

* To change the default models, edit `.env` and pull the new models via the
  Ollama CLI: e.g. `ollama pull llama3.2:3b`.  Then restart the API container.

* To reset everything, stop the containers and remove the `data/chroma` and
  `data/sources` directories.  On next startup the index will be rebuilt
  from scratch.

## Pushing to GitHub

This project contains only source code and configuration files.  To push it to
your own GitHub repository:

```bash
git init
git add .
git commit -m "Initial local RAG stack"
git branch -M main
git remote add origin https://github.com/<your‑username>/<repo‑name>.git
git push -u origin main
```

The `.env` file is not committed by default (see `.gitignore`).  Do not push
any secrets or API keys.
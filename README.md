# AgenticRAG-Chatbot

**Overview**
- **Project:** AgentRAG-Chatbot — an evidence-grounded question-answering system that uses a retrieval-augmented generation (RAG) pipeline.
- **Components:** backend API (FastAPI), frontend UI (Streamlit), agent orchestration (CrewAI), document ingestion (llama-index + Chroma), and vector store persistence (`doc_vector_store`).

**Repository Structure (important files)**
- `Dockerfile`: container build instructions; uses `start.sh` inside the image.
- `start.sh`: Bash script that runs ingestion, the backend (uvicorn) and the frontend (Streamlit).
- `env_template.txt`: template for required environment variables.
- `requirements.txt`: Python dependencies used by the project.
- `src/`: main source tree with the following notable packs:
	- `src/backend_src/`: FastAPI app and API routes (`main.py`, `api/chat.py`, `services/chat.py`).
	- `src/frontend_src/`: Streamlit-based frontend (`app.py`).
	- `src/agents_src/`: CrewAI agents, tasks and tools (agents, `crew.py`, `tools/rag_qa_tool.py`, LLM wrappers).
	- `src/rag_doc_ingestion/`: ingestion pipeline to build a Chroma-backed vector store from files (`ingest_docs.py`).
	- `doc_dir/`: place your documents to ingest (local path configurable).
	- `doc_vector_store/`: Chroma persistent store (created by ingestion).

**How it works (quick)**
- Documents in `doc_dir/` are read, chunked, embedded (HuggingFace embeddings), and stored in a Chroma collection via the ingestion script.
- The agent toolkit (`rag_query_tool`) queries the Chroma-backed index and then the CrewAI `qa_agent` / `qa_crew` produces an answer grounded in retrieved documents.
- The FastAPI backend exposes a `POST /chat/answer` endpoint that accepts a chat history and returns the agent's response.
- The Streamlit frontend calls the backend to present a chat UI.

**Setup (local, non-Docker)**
1. Create and activate a virtual environment (Windows PowerShell example):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

3. Copy `env_template.txt` to a `.env` file and edit the values (or set environment variables directly). Example (PowerShell):

```powershell
Copy-Item env_template.txt .env
# Then open .env and set GROQ_API_KEY and paths, or set variables inline like:
$env:GROQ_API_KEY = 'your_groq_api_key'
$env:DOCUMENTS_DIR = 'C:\path\to\doc_dir'
$env:VECTOR_STORE_DIR = 'C:\path\to\doc_vector_store'
```

4. Create the vector store (one-time):

```powershell
python -m src.rag_doc_ingestion.ingest_docs
```

5. Run backend (FastAPI) and frontend (Streamlit) manually for development:

```powershell
# Start backend
uvicorn src.backend_src.main:app --host 0.0.0.0 --port 8000
# In another terminal (or background), start frontend
streamlit run src/frontend_src/app.py --server.port 8501 --server.address 0.0.0.0
```

Access:
- Frontend: http://localhost:8501
- Backend API docs: http://localhost:8000/docs (FastAPI OpenAPI)

**Using Docker**
- Build the image (from repo root):

```powershell
docker build -t agentrag .
```

- Run the container (map ports and pass environment):

```powershell
docker run --rm -p 8000:8000 -p 8501:8501 --env-file .env agentrag
```

Notes:
- The image's `CMD` runs `start.sh`, which runs ingestion, starts the backend in background and runs Streamlit in foreground. Ensure `.env` or environment variables are provided to the container.

**Configuration / Important environment variables**
- `GROQ_API_KEY`: API key used by the Groq LLM integration (set to your key).
- `DOCUMENTS_DIR`: path to the directory containing source documents to ingest.
- `VECTOR_STORE_DIR`: path used by Chroma to persist the vector store (e.g., `doc_vector_store/`).
- `COLLECTION_NAME`: Chroma collection name used by ingestion and query tools.
- `MODEL_NAME`, `MODEL_TEMPERATURE`: LLM configuration set for querying/generation.
- `CHAT_ENDPOINT_URL`: URL the frontend uses to call the backend endpoint (defaults to `http://localhost:8000/chat/answer`).

**Developer notes & pointers**
- API endpoint: `POST /chat/answer` — accepts a JSON body `{"chat_history": [{"role": "user|assistant", "content": "..."}, ...]}`. See `src/backend_src/api/chat.py` and `src/backend_src/services/chat.py` for request handling and crew kickoff.
- Agent orchestration: `src/agents_src/crew.py` instantiates `qa_crew` using CrewAI agents and tasks defined in `src/agents_src/`.
- RAG tool: `src/agents_src/tools/rag_qa_tool.py` interacts with the Chroma vector store and llama-index query engine.
- Ingestion: `src/rag_doc_ingestion/ingest_docs.py` uses `SimpleDirectoryReader` and creates the Chroma-backed `VectorStoreIndex`.

**Troubleshooting**
- If ingestion fails, check `DOCUMENTS_DIR` path and file readability.
- If Chroma cannot open or persist, confirm `VECTOR_STORE_DIR` exists and is writable.
- Model/LLM errors: verify `GROQ_API_KEY` and `MODEL_NAME` compatibility with installed LLM integrations.

**Next steps / Suggestions**
- Add example documents under `doc_dir/` and commit a small sample set for testing.
- Provide a `docker-compose.yml` that mounts local `doc_dir` and `doc_vector_store` for development ease.
- Add a small Postman/HTTP example for the `POST /chat/answer` request and expected response.

If you'd like, I can:
- create `docker-compose.yml` for local development;
- add a sample `doc_dir/` document for quick verification;
- or open a PR with these changes and run the container locally.

---
*Generated by a repository scan — edit any paths or environment variables to match your system.*
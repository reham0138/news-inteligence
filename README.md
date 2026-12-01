<div align="center">

<h1>News Intelligence</h1>

<p>Classify news, discover related stories, and create fact-aware summaries.</p>

<p>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI" /></a>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/Frontend-React%2019-61DAFB?logo=react&logoColor=111827" alt="React 19" /></a>
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-7-3178C6?logo=typescript&logoColor=white" alt="TypeScript 7" /></a>
</p>

<p>
  <a href="#features">Features</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#api">API</a> ·
  <a href="#tests">Tests</a>
</p>

</div>

> **Model files required:** the trained classifier and corpus index are not included in Git. Add `model_bundle.joblib`, `corpus_embeddings.npy`, and `corpus.csv` to `backend/artifacts/` before starting the API. See [Model artifacts](#model-artifacts).

## Features

- **Classify articles:** predict one of 14 news categories and return class probabilities.
- **Find related coverage:** rank articles from the local corpus by semantic similarity.
- **Search by meaning:** search the corpus with a natural-language query and optional category filter.
- **Generate a briefing:** use an Ollama-backed agent to produce a headline, key points, and a summary.
- **Review results:** explore confidence, related stories, and model metadata in a responsive React interface.

Classification and retrieval run without a generative LLM. Ollama is only needed for the summarization feature.

## How it works

```mermaid
flowchart LR
    A[Article or query] --> B[Text cleaning]
    B --> C[BGE-large embeddings]
    C --> D[Calibrated LinearSVC]
    C --> E[Cosine-similarity retrieval]
    D --> F[Predictions]
    E --> G[Related articles]
    F --> H[FastAPI]
    G --> H
    A --> I[Summary agent]
    I --> J[Ollama LLM]
    J --> H
    H --> K[React interface]
```

### Classification and retrieval

The backend encodes article text with `BAAI/bge-large-en-v1.5` and passes the resulting 1,024-dimensional vector to a `CalibratedClassifierCV` model built around `LinearSVC`. The same normalized vector can be reused for similarity retrieval, avoiding a second embedding pass during article analysis.

Similarity search ranks the normalized corpus vectors by cosine similarity. It is retrieval from the project's local index, not live news search or a generated answer.

### Summarization

The summary agent coordinates article inspection, classification, related-story lookup, key-point extraction, and summary writing. Backend code validates tool calls and enforces per-request step and token limits. If the selected model does not support tool calling, the agent has a structured-output fallback.

The default local model is `qwen3:0.6b`, served by Ollama. `gemma3:1b` is another tested option. Summaries are drafts and should be checked against the source article.

### Reported model evaluation

The model-development comparison reported a validation macro F1 of **0.792**, a held-out test macro F1 of **0.797**, and 5-fold cross-validation macro F1 of **0.793 ± 0.008**. These are results from that experiment, not a guarantee for other datasets or retraining runs. The training script computes fresh evaluation metrics when run.

For model details, categories, evaluation context, and intended use, see the [Model Card](docs/MODEL_CARD.md). For component boundaries and request flows, see [System Architecture](docs/ARCHITECTURE.md).

## Technology

| Area | Technologies |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS v4 |
| API | FastAPI, Pydantic, Uvicorn |
| NLP | Sentence Transformers, `BAAI/bge-large-en-v1.5` |
| Classification | scikit-learn, calibrated `LinearSVC` |
| Retrieval | NumPy, normalized dense vectors, cosine similarity |
| Summarization | Tool-using agent, Ollama, structured JSON output |

## Getting started

### Requirements

- Python 3.10 or newer.
- Node.js `^20.19.0` or `>=22.12.0` and npm.
- The [model artifacts](#model-artifacts) required by the backend.
- Ollama is optional and is only required for article summaries.

### 1. Install backend dependencies

From the repository root, create and activate a virtual environment.

**Windows PowerShell**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

**macOS / Linux**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

### 2. Prepare model artifacts

The backend checks for its artifacts during startup. If you have a compatible bundle and corpus index, place them in `backend/artifacts/`. Otherwise, see [Model artifacts](#model-artifacts) for the training inputs and command.

On the first startup, Sentence Transformers may download `BAAI/bge-large-en-v1.5` if it is not already cached.

### 3. Start the backend

In a terminal with the backend virtual environment activated:

```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Wait for the API startup to finish, then visit:

- Health check: <http://127.0.0.1:8000/health>
- Interactive API documentation: <http://127.0.0.1:8000/docs>

### 4. Start the frontend

Open a second terminal at the repository root:

```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open <http://127.0.0.1:5173>. Keep both development servers running while using the application.

To use a different backend URL, copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_URL`. For example:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Restart the Vite development server after changing frontend environment variables. Never put model credentials or private API keys in frontend variables.

### 5. Enable summaries (optional)

Install and start [Ollama](https://ollama.com/), then download the default model:

```bash
ollama pull qwen3:0.6b
ollama serve
```

If Ollama is already running as a background service, the `ollama serve` command is not needed. Without a configured LLM provider, classification, retrieval, and corpus search remain available, but summarization does not.

## Usage

1. Open <http://127.0.0.1:5173> after starting both the backend and frontend.
2. Paste an article of at least 20 words, then select **Classify article** to see its predicted category, probabilities, and related stories.
3. Choose a summary length and select **Generate summary**. This feature requires Ollama or another configured LLM provider.
4. Use **Explore the signal** to search the indexed corpus, optionally filtering results by category.

The API can also be explored at <http://127.0.0.1:8000/docs>.

## Model artifacts

The generated serving artifacts are excluded from Git. The backend requires all three files below in `backend/artifacts/`:

| File | Purpose |
|---|---|
| `model_bundle.joblib` | Trained classifier, class labels, embedding metadata, and metrics |
| `corpus_embeddings.npy` | Normalized vectors used for retrieval |
| `corpus.csv` | Article IDs, titles, snippets, and categories aligned with the vectors |

To regenerate them, you need:

1. A cleaned CSV with `title`, `content`, and `category` columns.
2. A `.npy` embedding matrix generated with `BAAI/bge-large-en-v1.5` from that exact CSV in the same row order.

From the `backend/` directory, run:

```bash
python -m training.train \
  --data "PATH/TO/cleaned_news.csv" \
  --embeddings "PATH/TO/news_embeddings.npy"
```

The command evaluates the classifier and writes the serving files and metrics to `backend/artifacts/` by default. Use `--out` to choose another output directory or `--embedding-model` to record a different compatible model name. The embedding model configured for the API must match the one recorded in the bundle.

## API

The API uses `/api/v1` for versioned application endpoints. Article classification and analysis require at least 20 words; articles shorter than the recommended 200 words receive a reliability warning.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Report whether the inference engine is ready |
| `GET` | `/api/v1/meta` | Return categories, model metadata, corpus size, and metrics |
| `POST` | `/api/v1/classify` | Classify an article and return top category predictions |
| `POST` | `/api/v1/analyze` | Classify an article and retrieve similar stories |
| `POST` | `/api/v1/search` | Search the corpus by semantic similarity |
| `POST` | `/api/v1/summarize` | Generate a headline, key points, and summary |

Request and response schemas are available in the interactive [API documentation](http://127.0.0.1:8000/docs) while the backend is running.

## Configuration

Backend settings can be overridden with environment variables. The frontend only needs `VITE_API_URL`.

| Variable | Default | Description |
|---|---|---|
| `ARTIFACTS_DIR` | `backend/artifacts` | Directory containing the model and corpus files |
| `EMBEDDING_MODEL` | `BAAI/bge-large-en-v1.5` | Sentence embedding model used at inference |
| `MIN_WORDS` | `20` | Minimum article length for classification and analysis |
| `RECOMMENDED_WORDS` | `200` | Length below which the API returns a reliability warning |
| `CONFIDENCE_THRESHOLD` | `0.50` | Threshold used for the prediction confidence flag |
| `CORS_ORIGINS` | `localhost` and `127.0.0.1` on ports `5173` and `3000` | Comma-separated browser origins allowed by the API |
| `LLM_PROVIDER` | `ollama` | Summary provider (`ollama` or `huggingface`) |
| `LOCAL_LLM_URL` | `http://localhost:11434/v1` | OpenAI-compatible local Ollama endpoint |
| `LOCAL_LLM_MODEL` | `qwen3:0.6b` | Model name sent to the local provider |
| `HF_API_KEY` | unset | Optional credential when using the Hugging Face provider |

`VITE_API_URL` is public browser configuration; it must not contain secrets.

## Tests

Backend tests use fake embeddings and scripted LLM responses. From `backend/` with development dependencies installed:

```bash
pytest
```

Frontend checks from `frontend/`:

```bash
npm run typecheck
npm run build
```

These tests verify application behavior and API contracts. They do not measure real-world summary quality or replace an end-to-end evaluation with the production artifacts and an actual Ollama model.

## Repository layout

```text
.
├── backend/
│   ├── app/                 # FastAPI app, inference engine, embeddings, and summary agent
│   ├── artifacts/           # Local generated model and corpus files (git-ignored)
│   ├── tests/               # API, agent, and local-LLM tests
│   └── training/            # Classifier evaluation and artifact export
├── docs/
│   ├── ARCHITECTURE.md
│   └── MODEL_CARD.md
└── frontend/
    ├── public/images/       # Category artwork
    └── src/                 # React application and typed API client
```

## Limitations

- The classifier is designed for English-language news and may perform worse on other languages, domains, or emerging topics.
- A confidence probability or threshold is not a guarantee that a prediction is correct.
- Similarity indicates embedding-space proximity, not factual agreement or source credibility.
- The corpus is local and static; the application does not ingest live news.
- LLM-generated summaries can omit context or introduce errors. Verify names, numbers, dates, attribution, and claims against the source.
- The BGE model is comparatively large; its first download and load may take time and require sufficient memory.

## Future improvements

- Add a scheduled news-ingestion pipeline with source links and publication timestamps.
- Track dataset and model versions to make retraining and evaluation easier to reproduce.
- Evaluate multilingual encoders and expand the category taxonomy beyond English-language news.
- Add deployment guidance, monitoring, and rate limits for a hosted environment.

## License

No license has been specified. Until a license is added, this repository should not be assumed to grant permission to reuse or redistribute its contents.

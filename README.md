# gy-ollama-translate

**English** | [繁體中文](zh_README.md)

An unlimited-length, highly efficient, and asynchronous text translation service powered by FastAPI and Ollama.

This project specifically addresses the input length (context window) limitations inherent in Large Language Models (LLMs). By utilizing the built-in `TokenChunker`, it intelligently and elegantly segments ultra-long texts based on paragraphs and sentence boundaries. Subsequently, it leverages concurrency to process these chunks simultaneously with the Ollama model, significantly boosting translation efficiency for massive documents.

## Project Structure

```text
gy-ollama-translate/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI core service and API routing
│   ├── config.py                  # Environment variable settings
│   ├── models.py                  # Pydantic data models and schemas
│   ├── services/
│   │   ├── __init__.py
│   │   └── ollama_service.py      # Asynchronous translation logic interacting with Ollama API
│   └── utils/
│       ├── __init__.py
│       └── token_chunker.py       # Intelligent text chunking tool
├── scripts/
│   └── ollama_translate.py        # CLI translation script (for testing/terminal usage)
├── tests/
│   ├── __init__.py
│   └── test_token_chunker.py      # Test cases and examples for TokenChunker
├── .env.example                   # Example environment variables file
├── requirements.txt               # Project dependencies
├── README.md                      # English documentation
├── Dockerfile                     # Dockerfile
├── docker-compose.yml             # docker-compose.yml
└── zh_README.md                   # Traditional Chinese documentation
```

## Features
- **Intelligent Chunking (`TokenChunker`)**: Implements soft and hard constraints based on `tiktoken` to accurately separate excessively long articles by paragraphs and sentences while strictly preserving semantic integrity.
- **Asynchronous Parallel Translation**: Utilizes `httpx.AsyncClient` and `asyncio.gather` within FastAPI to send multiple text chunks to Ollama simultaneously, multiplying translation speeds (Note: ensure your hardware can support high concurrency).
- **Built-in CLI Tool**: Includes a standalone Python script `scripts/ollama_translate.py` for terminal-based, synchronous translation complete with a progress bar.
- **High Extensibility**: Built on a modern FastAPI architecture, making it easy to swap model schemas or integrate with databases and other services later on.

## Getting Started

### 1. Environment Setup & Dependency Installation
We highly recommend using [uv](https://github.com/astral-sh/uv) for package and environment management due to its blazing speed.

Ensure `uv` (and Python 3.9+) is installed, then run the following commands to create a virtual environment and install dependencies:

```bash
# Create virtual environment
uv venv

# Activate on Windows
.venv\Scripts\activate

# Activate on Linux/Mac
source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt
```

### 2. Environment Configuration & Ollama Connection
- Make sure you have an accessible Ollama server and have pulled the necessary translation model (the default model is `translategemma:12b`).

If you don't have an Ollama environment yet, you can quickly spin one up using Docker:
```bash
# Start Ollama container (with GPU support)
docker run -d --gpus=all -v ollama:/root/.ollama -p 11434:11434 -e OLLAMA_KEEP_ALIVE=-1 --name ollama ollama/ollama

# Enter the container and pull the default translation model
docker exec -it ollama ollama pull translategemma:12b
```

### 3. Setting up Environment Variables (.env)
Project configuration parameters have been extracted to environment variables. Copy `.env.example` to `.env` to customize your setup:
```bash
cp .env.example .env
```
In the `.env` file, you can modify the following parameters to match your network configuration:
```ini
OLLAMA_CHAT_URL=http://localhost:11434/api/chat
OLLAMA_DEFAULT_MODEL=translategemma:12b
API_HOST=0.0.0.0
API_PORT=8000
```

### 4. Starting the FastAPI Server

Start the server using `uv run`:

```bash
uv run python app/main.py
# Or using the raw uvicorn command:
# uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Once started, the server will run on the configured IP and Port (e.g., `http://0.0.0.0:8000`). You can navigate to `http://127.0.0.1:8000/docs` to use the auto-generated Swagger UI for API testing.

### 5. API Usage (POST `/translate`)

Send a JSON request to translate a large text block:
```json
{
  "text": "This is a very long article...",
  "source_lang": "English",
  "target_lang": "Traditional Chinese",
  "model": "translategemma:12b",
  "max_tokens": 800
}
```

The server will utilize the TokenChunker to split the text, fire off parallel translation requests to Ollama, and ultimately return a reconstructed translation along with meta-statistics.

Below is an example of querying the API using the Python `requests` library:
```python
import requests

url = "http://127.0.0.1:8000/translate"
payload = {
    "text": "This is a very long article...\nThe weather is excellent today, perfect for going out.",
    "source_lang": "English",
    "target_lang": "Traditional Chinese",
    "model": "translategemma:12b",
    "max_tokens": 800
}

response = requests.post(url, json=payload)

if response.status_code == 200:
    data = response.json()
    print("Translation Result:")
    print(data["translated_text"])
    print(f"\nStats: {data['chunks_count']} chunks, {data['total_tokens_estimated']} tokens estimated.")
else:
    print(f"Request failed: {response.status_code}, {response.text}")
```

### 6. Command Line (CLI) Testing
If you prefer not to start the FastAPI server and just want to observe the translation progress directly from the terminal, run:
```bash
uv run python scripts/ollama_translate.py
```
This executes a synchronous iteration loop to Ollama, complete with a `tqdm` progress bar.

### 7. Running Tests
```bash
uv run pytest tests/
# Or execute the script directly to inspect chunking behaviors:
uv run python tests/test_token_chunker.py
```

## Docker Deployment

This project includes a `Dockerfile` and `docker-compose.yml` for containerized deployment.

### Build & Run with Docker
```bash
# Build the image
docker build -t gy-ollama-translate .

# Run the container (reads settings from .env)
docker run -d -p 8000:8000 --env-file .env --name gy-translate gy-ollama-translate
```

### Using Docker Compose (Recommended)
```bash
# Start (auto build + run)
docker compose up -d

# Stop
docker compose down
```

## License & Acknowledgement

The core algorithm of this project (specifically the smart paragraph chunking logic found in `TokenChunker`) profoundly references and adapts the **[hydropix/TranslateBooksWithLLMs](https://github.com/hydropix/TranslateBooksWithLLMs)** project.

We deeply appreciate the open-source contributions by `hydropix`. Users of this repository must respect the original author's licensing criteria.

Because the upstream project uses the **GNU Affero General Public License v3.0 (AGPL-3.0)**, subject to the Copyleft provisions, `gy-ollama-translate` must also be open-source and is released under the identical **AGPL-3.0** License. For full terms and conditions, please refer to the `LICENSE` file included in this specific directory.

If you intend to use this project for commercial purposes or as a Network Service accessible to public users, you must understand a core stipulation of AGPL-3.0: **You must make the complete, modified server-side source code available to any users who interact with the service over a network.**

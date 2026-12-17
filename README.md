# Aegis

**A local AI agent for small operations tasks.** Aegis is a Python project for exploring how an LLM can call tools: it can look up one of three example orders, evaluate basic arithmetic, and return a natural language answer through a small web interface.

The model runs through [Ollama](https://ollama.com/) on your computer. The order data is sample data stored in Python; this is a learning project, not a live support system.

## Stack

- Python and FastAPI for the API and web server
- Ollama with `qwen3:4b` for local inference
- Python functions for order lookup and arithmetic
- Plain HTML, CSS, and JavaScript for the chat page

This version does not use LangGraph, PostgreSQL, Docker, or a retrieval system. Those would be separate additions, not current features.

## Run it

You need Python 3.10 or later and [Ollama](https://ollama.com/) installed. Pull the model once:

```bash
ollama pull qwen3:4b
```

Create and activate a virtual environment, then install the packages:

```powershell
# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start the app from the project directory:

```bash
python -m uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) for the web page. Keep the terminal open while using it. Ollama needs to be running separately. The first answer can take longer while the model loads into memory.

## Try it

Use the buttons on the page, or send a request directly:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What is the status of order 1002?"}'
```

Sample order IDs: `1001`, `1002`, and `1003`. To use the interactive API docs, visit [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). The `/health` endpoint only checks that FastAPI is responding; it does not check Ollama.

## Project files

```text
app/main.py       FastAPI routes
app/static/       Web interface
agent.py          Ollama conversation and tool dispatch
calculate.py      Restricted arithmetic evaluator
tools.py          Example order records and lookup
service.py        Direct Ollama prompt helper
examples/         Small command-line demos
```

## Known limitations

- The order data is hard-coded and resets when the code changes; it is not connected to a database.
- The agent handles one tool-calling round per request.
- Ollama must be available locally, and the model name is set in `agent.py`.
- There is no authentication, persistent chat history, or production monitoring.
- A model may still make mistakes. Check its responses before acting on them.

## License

No license has been chosen for this project yet.


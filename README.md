# Aegis

Aegis is a small Python chatbot that can look up a few example orders and do basic arithmetic. I built it to learn how an LLM can call Python functions as tools. It runs locally with Ollama and has a small browser interface served by FastAPI.

The orders are sample data in `tools.py`. They are not connected to a store or order system.

## Try it

Example questions:

```text
What is the status of order 1002?
What is 250 multiplied by 18?
Can you check order 9000?
```

Order `1002` is a sample delayed phone order. Order `9000` is not in the sample data, so the lookup tool returns an error. A calculation such as `250 * 18` returns `4500`. The assistant's wording can vary.

## Run locally

You need Python 3.10 or later and [Ollama](https://ollama.com/) installed. Pull the model:

```bash
ollama pull qwen3:4b
```

From this project directory, create a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

Start the app:

```bash
python -m uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Ollama needs to be running too. The first request can take a little longer while the model loads.

## What happens when you send a message

The page sends the message to `POST /chat`. FastAPI checks that it is between 1 and 2,000 characters, then `agent.py` sends it and the tool definitions to Ollama. If the model asks to use a tool, Aegis runs `order_status` or `calculate` in Python and sends the result back to the model for its reply.

```text
Browser → FastAPI → Ollama
                       ├─ reply directly
                       └─ call Python tool → Ollama → reply
```

`order_status` looks up IDs `1001`, `1002`, and `1003` in a Python dictionary. `calculate` parses an arithmetic expression and supports `+`, `-`, `*`, `/`, and unary minus. It uses Python's AST parser rather than `eval`.

## API

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/` | Opens the chat page |
| `POST` | `/chat` | Gets an assistant response |
| `GET` | `/health` | Checks that FastAPI is responding |
| `GET` | `/docs` | Opens FastAPI's interactive API docs |

Example request:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What is the status of order 1002?"}'
```

Example response (the exact wording may differ):

```json
{"response":"Order 1002 is delayed."}
```

The `/health` route only checks the web server. It does not check whether Ollama is available.

## Files

```text
app/main.py          FastAPI routes and request validation
app/static/          Browser page, JavaScript, and CSS
agent.py             Ollama setup and tool dispatch
tools.py             Example orders and order lookup
calculate.py         Restricted arithmetic tool
service.py           Direct Ollama prompt helper
examples/            Small command-line examples
requirements.txt     Python dependencies
```

The model name (`qwen3:4b`) and Ollama timeout (120 seconds) are set in `agent.py`.

## What this version does not do

There is no database, persistent chat history, login, or connection to a real order system. The agent handles one tool-calling round per request. Ollama must be available locally, and model answers can be wrong, so this is for learning and demonstration only. No license has been selected yet.

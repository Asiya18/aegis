# Aegis Shop Support

Aegis is a local demo of an AI assistant for a small online shop. It can look up delivery details, check a 30-day return window, record a return request, and record a request to change an order before it ships.

The shop and customers are fictional. Requests stay in memory while the app is running; nothing is sent to a real store, carrier, or customer.

![Aegis shop support page showing a live order tracking reply](docs/aegis-live.jpg)

## Try these

```text
Where is order AE-1042?
Can I return order AE-1043?
Please start a return for order AE-1043. The mug arrived chipped.
Can you change the address on order AE-1044 to 18 Willow Lane, Portland?
```

The four sample orders cover an in-transit order, a recently delivered order, an order still processing, and a delivered order outside the return window. Example data is in `tools.py`.

## Run it

Install [Ollama](https://ollama.com/) and Python 3.10 or later. Download the model:

```bash
ollama pull qwen3:4b
```

From the project directory, set up the Python environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate it with `source .venv/bin/activate`.

Start Aegis:

```bash
python -m uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Ollama must be running locally too. The first message may take longer while the model loads.

## What the assistant can do

| Tool | What it checks or records |
| --- | --- |
| `order_status` | Items, shipping status, estimated delivery, and demo tracking number |
| `check_return_eligibility` | Whether a delivered order is within the sample shop's 30-day return window |
| `request_return` | Adds an eligible return request with a short reason and `Pending review` status |
| `request_order_change` | Records a requested change for an order in `Processing` or `Preparing` status |

These Python tools make the decisions about eligibility and order state. The model interprets the customer's message, calls a tool, and explains the result. It is instructed to describe requests as pending review, not as completed changes or approved refunds.

The order dates and days-since-delivery values are fixed sample data so the examples behave consistently. Return requests and change requests are stored in Python lists and disappear when the server restarts.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Shop support chat page |
| `POST` | `/chat` | Send a support question |
| `GET` | `/health` | Check whether FastAPI is responding |
| `GET` | `/docs` | Interactive API documentation |

Example request:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Where is order AE-1042?"}'
```

The response is JSON containing the assistant's reply:

```json
{"response":"Order AE-1042 is in transit and is estimated to arrive on November 27, 2026."}
```

The wording can vary. `/health` checks the web server, not the Ollama connection.

## Project files

```text
app/main.py          FastAPI app and chat endpoint
app/static/          Shop support page, browser code, and styles
agent.py             Ollama prompt and support-tool dispatch
tools.py             Sample orders, return checks, and request records
calculate.py         Standalone restricted arithmetic example
service.py           Direct Ollama prompt helper
examples/            Small command-line demos
requirements.txt     Python dependencies
```

The model (`qwen3:4b`) and Ollama timeout are set in `agent.py`.

## Limits

This is a portfolio and learning demo, not a live support system. It has no database, login, real shipping integration, or persistent history. Request records are in memory, and each chat request starts without earlier conversation context. The model may phrase a reply incorrectly, so the tool results and demo behavior should be checked before extending this into a real service.


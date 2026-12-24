# Aegis Shop Support

Aegis is a local demo of an AI assistant for a small online shop. It can look up delivery details, check a 30-day return window, record a return request, and record a request to change an order before it ships.

The app starts with four sample orders. It stores orders, support requests, and conversations in SQLite.

![Aegis shop support page showing a live order tracking reply](docs/aegis-live.jpg)

## Try these

```text
Where is order AE-1042?
Can I return order AE-1043?
Please start a return for order AE-1043. The ceramic set arrived chipped.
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

The tools check order state and return eligibility. Clear questions with an order ID go directly to the relevant tool. Other questions can be routed by the local model. Aegis formats tool results into short replies and reports new requests as pending review.

The return window is calculated from the delivery date. Return and change requests are saved in `data/aegis.db` with a pending review status. The database is created and seeded on first use.

The browser keeps the current conversation ID. When you return to the page, Aegis loads the saved messages. Choose **New chat** to start another conversation. The model receives the latest 20 messages as context.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Shop support chat page |
| `POST` | `/chat` | Send a support question |
| `GET` | `/health` | Check whether FastAPI is responding |
| `GET` | `/docs` | Interactive API documentation |
| `GET` | `/conversations/{conversation_id}` | Load saved messages |
| `POST` | `/orders` | Add an order |
| `GET` | `/orders/{order_id}` | Read an order |
| `PUT` | `/orders/{order_id}/shipment` | Update shipment details |
| `GET` | `/requests` | List return and change requests |
| `PATCH` | `/requests/{request_id}` | Set a request to `Approved` or `Rejected` |

Example request:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Where is order AE-1042?"}'
```

The response is JSON containing the assistant's reply:

```json
{"response":"Order AE-1042 is in transit.","conversation_id":"<conversation UUID>"}
```

The wording can vary. `/health` checks the web server, not the Ollama connection.

Use `/docs` to add orders, update shipment details, or review requests. An order includes an ID, customer, items, status, and date placed. A delivered order also needs a delivery date.

## Project files

```text
app/main.py          FastAPI app and chat endpoint
app/static/          Shop support page, browser code, and styles
agent.py             Ollama prompt and support-tool dispatch
tools.py             Sample orders, return checks, and request records
database.py          SQLite storage and sample order setup
calculate.py         Standalone restricted arithmetic example
service.py           Direct Ollama prompt helper
examples/            Small command-line demos
requirements.txt     Python dependencies
```

The model (`qwen3:4b`) and Ollama timeout are set in `agent.py`.



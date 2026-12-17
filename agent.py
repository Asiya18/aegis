"""Tool-enabled operations agent powered by Ollama."""

import ollama

from calculate import calculate
from tools import order_status

MODEL = "qwen3:4b"
SYSTEM_PROMPT = """You are Aegis, a concise assistant for simple operations questions.
Use order_status for questions about the example orders and calculate for arithmetic.
Never invent order details. If a tool reports an error, explain it plainly.
For other questions, be clear about what this small demo can and cannot do."""

client = ollama.Client(timeout=120)
TOOL_FUNCTIONS = {"order_status": order_status, "calculate": calculate}


def run_agent(user_message: str) -> str:
    """Answer a message, calling the available tools when useful."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    response = client.chat(
        model=MODEL,
        messages=messages,
        tools=list(TOOL_FUNCTIONS.values()),
    )

    if not response.message.tool_calls:
        return response.message.content

    messages.append(response.message)
    for tool_call in response.message.tool_calls:
        name = tool_call.function.name
        function = TOOL_FUNCTIONS.get(name)
        if function is None:
            result = {"error": "Unknown tool"}
        else:
            try:
                result = function(**tool_call.function.arguments)
            except (TypeError, ValueError) as exc:
                result = {"error": str(exc)}
        messages.append({"role": "tool", "tool_name": name, "content": str(result)})

    final_response = client.chat(model=MODEL, messages=messages)
    return final_response.message.content


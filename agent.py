"""Local order-support assistant powered by Ollama."""

import ollama

from tools import (
    check_return_eligibility,
    order_status,
    request_order_change,
    request_return,
)

MODEL = "qwen3:4b"
SYSTEM_PROMPT = """You are Aegis, the support assistant for a small online shop demo.
Use the tools for order status, return eligibility, return requests, and order changes.
Only give order facts returned by a tool. Ask for an order ID when one is needed.
Return and change requests are demo records with status Pending review; never say a
request is approved, completed, refunded, or changed. Explain when an order is not
eligible and state the reason returned by the tool. The records are fictional.
For questions outside this shop demo, say what you can help with."""

client = ollama.Client(timeout=120)
TOOL_FUNCTIONS = {
    "order_status": order_status,
    "check_return_eligibility": check_return_eligibility,
    "request_return": request_return,
    "request_order_change": request_order_change,
}


def run_agent(user_message: str) -> str:
    """Answer a message, calling support tools when needed."""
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


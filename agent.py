"""Local order-support assistant powered by Ollama."""

import re

import ollama

from tools import (
    check_return_eligibility,
    order_status,
    request_order_change,
    request_return,
)

MODEL = "qwen3:4b"
MODEL_OPTIONS = {"num_ctx": 2048, "num_predict": 256}
SYSTEM_PROMPT = """You are Aegis, the support assistant for a small online shop.
Use the tools for order status, return eligibility, return requests, and order changes.
Only give order facts returned by a tool. Ask for an order ID when one is needed.
Only record a return or change request when the customer asks you to do so.
Return and change requests are saved with status Pending review; never say a
request is approved, completed, refunded, or changed. Explain when an order is not
eligible and state the reason returned by the tool.
For questions outside shop support, say what you can help with."""

client = ollama.Client(timeout=120)
TOOL_FUNCTIONS = {
    "order_status": order_status,
    "check_return_eligibility": check_return_eligibility,
    "request_return": request_return,
    "request_order_change": request_order_change,
}

ORDER_ID = re.compile(r"\b[A-Z]{1,8}-[A-Z0-9]{2,}\b", re.IGNORECASE)


def route_support_question(message: str, history: list[dict]) -> str | None:
    """Handle clear shop requests with the same tools used by the model."""
    match = ORDER_ID.search(message)
    if not match and re.search(r"\b(it|that order|this order|the order)\b", message, re.IGNORECASE):
        for previous in reversed(history):
            match = ORDER_ID.search(previous["content"])
            if match:
                break
    if not match:
        return None

    order_id = match.group().upper()
    text = message.lower()
    if re.search(r"\b(do not|don't|never)\b", text):
        return "No request was recorded."
    if "return" in text:
        if not re.search(r"\bcan i\b|\beligible\b|\breturn window\b", text) and re.search(
            r"\b(start|request|initiate|submit|create)\b", text
        ):
            reason = re.search(r"\b(?:because|reason(?: is)?|arrived)\b\s*(.+)", message, re.IGNORECASE)
            if not reason:
                return "What is the reason for the return?"
            return format_tool_result("request_return", request_return(order_id, reason.group().strip()))
        return format_tool_result("check_return_eligibility", check_return_eligibility(order_id))
    if re.search(r"\b(change|update|cancel)\b", text):
        if not re.search(r"\b(please|can you|could you|i want|i'd like|cancel)\b", text) or re.search(r"\bcan i\b", text):
            return "Would you like to record a change request?"
        if not re.search(r"\b(to|address|quantity|item|cancel)\b", text):
            return "What would you like to change on the order?"
        return format_tool_result("request_order_change", request_order_change(order_id, message))
    if re.search(r"\b(where|track|tracking|status|delivery|shipping|shipped|order)\b", text):
        return format_tool_result("order_status", order_status(order_id))
    return None


def format_tool_result(name: str, result: dict) -> str:
    """Turn a support tool result into a short customer reply."""
    if "error" in result:
        return result["error"]
    if name == "order_status":
        parts = [f"Order {result['order_id']} is {result['status'].lower()}."]
        if result.get("estimated_delivery") and result["status"] != "Delivered":
            parts.append(f"Estimated delivery: {result['estimated_delivery']}.")
        if result.get("delivered_on"):
            parts.append(f"Delivered on {result['delivered_on']}.")
        if result.get("tracking"):
            parts.append(f"Tracking number: {result['tracking']}.")
        return " ".join(parts)
    if "request_id" in result:
        return f"Request {result['request_id']} was saved for review. Status: {result['status']}."
    if "reason" in result:
        return result["reason"]
    return "The request could not be completed."


def run_agent(user_message: str, history: list[dict] | None = None) -> str:
    """Answer a message, calling support tools when needed."""
    routed = route_support_question(user_message, history or [])
    if routed is not None:
        return routed
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history or [])
    messages.append({"role": "user", "content": user_message})
    response = client.chat(
        model=MODEL,
        messages=messages,
        tools=list(TOOL_FUNCTIONS.values()),
        options=MODEL_OPTIONS,
        think=False,
    )

    if not response.message.tool_calls:
        return "I can help with delivery, returns, or order changes. Please include an order ID."

    replies = []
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
        replies.append(format_tool_result(name, result))
    return "\n".join(replies)


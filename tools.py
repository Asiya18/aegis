"""Order lookup and support actions for Aegis Shop Support."""

from database import get_order, save_request

RETURN_WINDOW_DAYS = 30


def order_status(order_id: str) -> dict:
    """Return the shipping details for an order."""
    order = get_order(order_id)
    if order is None:
        return {"error": "Order not found. Check the ID, such as AE-1042."}
    return order


def check_return_eligibility(order_id: str) -> dict:
    """Check the shop's 30-day return window for a delivered order."""
    order = get_order(order_id)
    if order is None:
        return {"error": "Order not found. Check the ID, such as AE-1042."}
    if order["status"] != "Delivered" or order["days_since_delivery"] is None:
        return {"order_id": order["order_id"], "eligible": False,
                "reason": "A return can be requested after delivery."}
    days = order["days_since_delivery"]
    eligible = 0 <= days <= RETURN_WINDOW_DAYS
    return {
        "order_id": order["order_id"], "items": order["items"], "eligible": eligible,
        "days_since_delivery": days, "return_window_days": RETURN_WINDOW_DAYS,
        "reason": "Within the 30-day return window." if eligible else "Outside the 30-day return window.",
    }


def request_return(order_id: str, reason: str) -> dict:
    """Record a return request when the order is eligible."""
    eligibility = check_return_eligibility(order_id)
    if "error" in eligibility or not eligibility["eligible"]:
        return eligibility
    reason = reason.strip()
    if not reason:
        return {"error": "Please include a short reason for the return."}
    return save_request("return", eligibility["order_id"], reason[:300])


def request_order_change(order_id: str, change: str) -> dict:
    """Record a change request for an order that has not shipped."""
    order = get_order(order_id)
    if order is None:
        return {"error": "Order not found. Check the ID, such as AE-1042."}
    if order["status"] not in {"Processing", "Preparing"}:
        return {"order_id": order["order_id"], "accepted": False,
                "reason": "Changes are only available before an order ships."}
    change = change.strip()
    if not change:
        return {"error": "Describe the change you want to make."}
    return {"accepted": True, **save_request("change", order["order_id"], change[:300])}


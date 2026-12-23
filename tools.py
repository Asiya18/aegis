"""Order records and support actions for Aegis's small-shop demo."""

from copy import deepcopy


# Fictional orders. Return windows are represented as days since delivery so
# the examples stay stable regardless of the date the demo is run.
ORDERS = {
    "AE-1042": {
        "customer": "Maya Chen",
        "items": ["Canvas Weekender Bag"],
        "status": "In transit",
        "placed": "2026-11-18",
        "estimated_delivery": "2026-11-27",
        "tracking": "DEMO-884201",
        "days_since_delivery": None,
    },
    "AE-1043": {
        "customer": "Jonah Reed",
        "items": ["Ceramic Pour-over Set", "Filter Papers"],
        "status": "Delivered",
        "placed": "2026-11-12",
        "estimated_delivery": "2026-11-20",
        "delivered_on": "2026-11-19",
        "tracking": "DEMO-884202",
        "days_since_delivery": 8,
    },
    "AE-1044": {
        "customer": "Leila Morgan",
        "items": ["Wool Throw Blanket"],
        "status": "Processing",
        "placed": "2026-11-23",
        "estimated_delivery": "2026-12-01",
        "tracking": None,
        "days_since_delivery": None,
    },
    "AE-1045": {
        "customer": "Ravi Patel",
        "items": ["Insulated Travel Mug"],
        "status": "Delivered",
        "placed": "2026-10-05",
        "estimated_delivery": "2026-10-12",
        "delivered_on": "2026-10-11",
        "tracking": "DEMO-884203",
        "days_since_delivery": 47,
    },
}

CHANGE_REQUESTS = []
RETURN_REQUESTS = []
RETURN_WINDOW_DAYS = 30


def _find_order(order_id: str) -> dict | None:
    return ORDERS.get(order_id.strip().upper())


def order_status(order_id: str) -> dict:
    """Return the shipping details for a sample order."""
    order = _find_order(order_id)
    if order is None:
        return {"error": "Order not found. Check the ID, such as AE-1042."}
    return {"order_id": order_id.strip().upper(), **deepcopy(order)}


def check_return_eligibility(order_id: str) -> dict:
    """Check the demo shop's 30-day return window for a delivered order."""
    order = _find_order(order_id)
    if order is None:
        return {"error": "Order not found. Check the ID, such as AE-1042."}
    if order["status"] != "Delivered":
        return {
            "order_id": order_id.strip().upper(),
            "eligible": False,
            "reason": "A return can be requested after delivery.",
        }
    days = order["days_since_delivery"]
    eligible = days <= RETURN_WINDOW_DAYS
    return {
        "order_id": order_id.strip().upper(),
        "items": order["items"],
        "eligible": eligible,
        "days_since_delivery": days,
        "return_window_days": RETURN_WINDOW_DAYS,
        "reason": (
            "Within the 30-day return window."
            if eligible
            else "Outside the 30-day return window."
        ),
    }


def request_return(order_id: str, reason: str) -> dict:
    """Create a pending demo return request when the order is eligible."""
    eligibility = check_return_eligibility(order_id)
    if "error" in eligibility or not eligibility["eligible"]:
        return eligibility
    reason = reason.strip()
    if not reason:
        return {"error": "Please include a short reason for the return."}
    request = {
        "request_id": f"RET-{len(RETURN_REQUESTS) + 1:04d}",
        "order_id": order_id.strip().upper(),
        "reason": reason[:300],
        "status": "Pending review",
    }
    RETURN_REQUESTS.append(request)
    return request.copy()


def request_order_change(order_id: str, change: str) -> dict:
    """Record a change request for an order that has not shipped."""
    order = _find_order(order_id)
    if order is None:
        return {"error": "Order not found. Check the ID, such as AE-1042."}
    if order["status"] not in {"Processing", "Preparing"}:
        return {
            "order_id": order_id.strip().upper(),
            "accepted": False,
            "reason": "Changes are only available before an order ships.",
        }
    change = change.strip()
    if not change:
        return {"error": "Describe the change you want to make."}
    request = {
        "request_id": f"CHG-{len(CHANGE_REQUESTS) + 1:04d}",
        "order_id": order_id.strip().upper(),
        "change": change[:300],
        "status": "Pending review",
    }
    CHANGE_REQUESTS.append(request)
    return {"accepted": True, **request}


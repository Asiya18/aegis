"""Example order data and the agent's order lookup tool."""

ORDERS = {
    "1001": {
        "customer": "Demo Customer A",
        "product": "Laptop",
        "status": "Delivered",
    },
    "1002": {
        "customer": "Demo Customer B",
        "product": "Phone",
        "status": "Delayed",
    },
    "1003": {
        "customer": "Demo Customer C",
        "product": "Headphones",
        "status": "Shipped",
    },
}


def order_status(order_id: str) -> dict:
    """Return one example order, or an error when the ID is unknown."""
    order = ORDERS.get(order_id)
    if order is None:
        return {"error": "Order not found"}
    return order


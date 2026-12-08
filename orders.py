"""Given. Brightmart's order system (a small in-memory copy for the project)."""

ORDERS = {
    "BM-1042": {"order_id": "BM-1042", "item": "Redmi Note 13", "status": "out for delivery", "eta": "12 Dec"},
    "BM-1077": {"order_id": "BM-1077", "item": "Prestige mixer grinder", "status": "delivered on 2 Dec", "eta": None},
    "BM-1101": {"order_id": "BM-1101", "item": "boAt earbuds", "status": "packed, not shipped yet", "eta": "15 Dec"},
}


def get_order(order_id):
    """Return the order as a dict, or None if there is no such order."""
    return ORDERS.get(str(order_id).strip().upper())

"""SQLite storage for shop orders, review requests, and chat messages."""

import json
import sqlite3
from contextlib import closing, contextmanager
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "aegis.db"


@lru_cache(maxsize=1)
def initialize_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    today = date.today()

    def day(offset: int) -> str:
        return (today + timedelta(days=offset)).isoformat()

    orders = [
        ("AE-1042", "Maya Chen", ["Canvas Weekender Bag"], "In transit", day(-9), day(4), None, "DEMO-884201"),
        ("AE-1043", "Jonah Reed", ["Ceramic Pour-over Set", "Filter Papers"], "Delivered", day(-15), day(-8), day(-8), "DEMO-884202"),
        ("AE-1044", "Leila Morgan", ["Wool Throw Blanket"], "Processing", day(-2), day(7), None, None),
        ("AE-1045", "Ravi Patel", ["Insulated Travel Mug"], "Delivered", day(-54), day(-47), day(-47), "DEMO-884203"),
    ]
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY, customer TEXT NOT NULL, items TEXT NOT NULL,
                status TEXT NOT NULL, placed TEXT NOT NULL, estimated_delivery TEXT,
                delivered_on TEXT, tracking TEXT
            );
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL,
                order_id TEXT NOT NULL, details TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending review',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL,
                role TEXT NOT NULL, content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS messages_conversation ON messages(conversation_id, id);
        """)
        connection.executemany(
            "INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [(oid, customer, json.dumps(items), status, placed, eta, delivered, tracking)
             for oid, customer, items, status, placed, eta, delivered, tracking in orders],
        )


@contextmanager
def connection():
    initialize_database()
    with closing(sqlite3.connect(DB_PATH, timeout=15)) as db:
        db.row_factory = sqlite3.Row
        with db:
            yield db


def get_order(order_id: str) -> dict | None:
    with connection() as db:
        row = db.execute("SELECT * FROM orders WHERE order_id = ?", (order_id.strip().upper(),)).fetchone()
    if row is None:
        return None
    order = dict(row)
    order["items"] = json.loads(order["items"])
    delivered = order["delivered_on"]
    order["days_since_delivery"] = (date.today() - date.fromisoformat(delivered)).days if delivered else None
    return order


def create_order(order: dict) -> dict | None:
    order_id = order["order_id"].strip().upper()
    with connection() as db:
        try:
            db.execute(
                "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (order_id, order["customer"], json.dumps(order["items"]), order["status"],
                 order["placed"], order.get("estimated_delivery"), order.get("delivered_on"), order.get("tracking")),
            )
        except sqlite3.IntegrityError:
            return None
    return get_order(order_id)


def update_shipment(order_id: str, shipment: dict) -> dict | None:
    with connection() as db:
        cursor = db.execute(
            "UPDATE orders SET status = ?, estimated_delivery = ?, delivered_on = ?, tracking = ? WHERE order_id = ?",
            (shipment["status"], shipment.get("estimated_delivery"), shipment.get("delivered_on"),
             shipment.get("tracking"), order_id.strip().upper()),
        )
        if not cursor.rowcount:
            return None
    return get_order(order_id)


def save_request(kind: str, order_id: str, details: str) -> dict:
    with connection() as db:
        cursor = db.execute(
            "INSERT INTO requests (kind, order_id, details) VALUES (?, ?, ?)",
            (kind, order_id, details),
        )
        request_id = f"{'RET' if kind == 'return' else 'CHG'}-{cursor.lastrowid:04d}"
    return {"request_id": request_id, "order_id": order_id, "status": "Pending review"}


def list_requests() -> list[dict]:
    with connection() as db:
        rows = db.execute("SELECT * FROM requests ORDER BY id DESC").fetchall()
    return [_request_record(row) for row in rows]


def _request_record(row) -> dict:
    record = dict(row)
    number = record.pop("id")
    record["request_id"] = f"{'RET' if record['kind'] == 'return' else 'CHG'}-{number:04d}"
    return record


def review_request(request_id: str, status: str) -> dict | None:
    with connection() as db:
        rows = db.execute("SELECT * FROM requests").fetchall()
        for row in rows:
            record = _request_record(row)
            if record["request_id"] == request_id.upper():
                db.execute("UPDATE requests SET status = ? WHERE id = ?", (status, row["id"]))
                record["status"] = status
                return record
    return None


def get_messages(conversation_id: str, limit: int = 20) -> list[dict]:
    with connection() as db:
        rows = db.execute(
            "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id DESC LIMIT ?",
            (conversation_id, limit),
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def save_exchange(conversation_id: str, question: str, answer: str) -> None:
    with connection() as db:
        db.executemany(
            "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
            [(conversation_id, "user", question), (conversation_id, "assistant", answer)],
        )


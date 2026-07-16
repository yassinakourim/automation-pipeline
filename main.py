import os
import sqlite3
import logging
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

load_dotenv()

logging.basicConfig(
    filename="logs/errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI()

EXPECTED_TOKEN = "my-secret-token-123"
DB_PATH = "orders.db"
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")


class OrderPayload(BaseModel):
    order_id: int
    customer_name: str
    total: float
    created_at: str

#open a connection to the SQLite database 
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

#handle saving to DB
def save_order(payload: OrderPayload) -> bool:
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (order_id, customer_name, total, created_at) VALUES (?, ?, ?, ?)",
            (payload.order_id, payload.customer_name, payload.total, payload.created_at)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        logging.error(f"DB write failed for order {payload.order_id}: {e}")
        return False

#handle sending to Discord
async def send_discord_notification(payload: OrderPayload) -> int | None:
    if not DISCORD_WEBHOOK_URL:
        logging.error("DISCORD_WEBHOOK_URL not set — skipping notification")
        return None

    message = {
        "content": (
            f"**New Order Received**\n"
            f"Order ID: `{payload.order_id}`\n"
            f"Customer: {payload.customer_name}\n"
            f"Total: ${payload.total}\n"
            f"Time: {payload.created_at}"
        )
    }
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(DISCORD_WEBHOOK_URL, json=message, timeout=5.0)
            return response.status_code
    except httpx.TimeoutException:
        logging.error(f"Discord notification timed out for order {payload.order_id}")
        return None
    except httpx.RequestError as e:
        logging.error(f"Discord notification failed for order {payload.order_id}: {e}")
        return None

#startup event to initialize the database
@app.on_event("startup")
def startup_event():
    init_db()


#start of the webhook endpoint
@app.post("/webhook")
async def receive_webhook(payload: OrderPayload, authorization: str = Header(None)):
    if authorization != f"Bearer {EXPECTED_TOKEN}":
        raise HTTPException(status_code=401, detail="unauthorized")

    db_ok = save_order(payload)
    discord_status = await send_discord_notification(payload)

    return {
        "status": "accepted",
        "order_id": payload.order_id,
        "db_saved": db_ok,
        "discord_status": discord_status
    }
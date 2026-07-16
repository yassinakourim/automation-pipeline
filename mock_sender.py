import httpx
import random
import string
from datetime import datetime, timezone

RECEIVER_URL = "http://127.0.0.1:8000/webhook"
AUTH_TOKEN = "my-secret-token-123"  # must match what main.py expects later

def generate_mock_order() -> dict:
    order_id = random.randint(1000, 9999)
    customer_name = random.choice(["Alice", "Bob", "Charlie", "Dana"])
    total = round(random.uniform(10.0, 500.0), 2)

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "total": total,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def send_order(payload: dict):
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = httpx.post(RECEIVER_URL, json=payload, headers=headers, timeout=5.0)
        print(f"Sent: {payload}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except httpx.ConnectError:
        print("Connection failed — is main.py running yet? (that's expected right now)")
    except httpx.TimeoutException:
        print("Request timed out")

if __name__ == "__main__":
    mock_payload = generate_mock_order()
    send_order(mock_payload)
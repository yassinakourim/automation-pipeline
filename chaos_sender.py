import httpx

RECEIVER_URL = "http://127.0.0.1:8000/webhook"
AUTH_TOKEN = "my-secret-token-123"

def test_missing_fields():
    print("\n--- Test: missing required field ---")
    payload = {"order_id": 1234, "customer_name": "Bob"}  # missing total, created_at
    headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
    r = httpx.post(RECEIVER_URL, json=payload, headers=headers)
    print(r.status_code, r.json())

def test_wrong_types():
    print("\n--- Test: wrong data types ---")
    payload = {"order_id": "not-a-number", "customer_name": "Bob", "total": "abc", "created_at": "now"}
    headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
    r = httpx.post(RECEIVER_URL, json=payload, headers=headers)
    print(r.status_code, r.json())

def test_malformed_json():
    print("\n--- Test: corrupted JSON body ---")
    headers = {"Authorization": f"Bearer {AUTH_TOKEN}", "Content-Type": "application/json"}
    broken_json = '{"order_id": 1234, "customer_name":'  # truncated on purpose
    r = httpx.post(RECEIVER_URL, content=broken_json, headers=headers)
    print(r.status_code, r.text)

def test_empty_payload():
    print("\n--- Test: empty payload ---")
    headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
    r = httpx.post(RECEIVER_URL, json={}, headers=headers)
    print(r.status_code, r.json())

def test_wrong_token():
    print("\n--- Test: wrong auth token ---")
    payload = {"order_id": 1234, "customer_name": "Bob", "total": 50.0, "created_at": "now"}
    headers = {"Authorization": "Bearer wrong-token"}
    r = httpx.post(RECEIVER_URL, json=payload, headers=headers)
    print(r.status_code, r.json())

def test_missing_token():
    print("\n--- Test: no auth header at all ---")
    payload = {"order_id": 1234, "customer_name": "Bob", "total": 50.0, "created_at": "now"}
    r = httpx.post(RECEIVER_URL, json=payload)
    print(r.status_code, r.json())

if __name__ == "__main__":
    test_missing_fields()
    test_wrong_types()
    test_malformed_json()
    test_empty_payload()
    test_wrong_token()
    test_missing_token()
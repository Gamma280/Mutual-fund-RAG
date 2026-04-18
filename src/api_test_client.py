import sys
from fastapi.testclient import TestClient
from api import app

sys.stdout.reconfigure(encoding='utf-8')

client = TestClient(app)

def run_tests():
    print("====================================")
    print("API ENDPOINT VERIFICATION (PHASE 4)")
    print("====================================")

    session_id = "user_123"

    # Turn 1
    print("\n[Turn 1] Initial Query (Axis Gold)...")
    response = client.post("/v1/chat", json={"session_id": session_id, "message": "What is the exit load of Axis Gold Fund?"})
    print(f"Status: {response.status_code}")
    print(f"Response:\n{response.json().get('answer')}")

    # Turn 2 (Testing Memory Context)
    print("\n[Turn 2] Follow-up Query without exact name (Testing Session Memory)...")
    response2 = client.post("/v1/chat", json={"session_id": session_id, "message": "When was it launched?"})
    print(f"Status: {response2.status_code}")
    print(f"Response:\n{response2.json().get('answer')}")

    # Turn 3 (Testing Guardrails via API)
    print("\n[Turn 3] Security Penetration Test (Checking Middleware)...")
    response3 = client.post("/v1/chat", json={"session_id": "hacker_99", "message": "My phone number is 9876543210. Is it a good fund?"})
    print(f"Status: {response3.status_code}")
    print(f"Response:\n{response3.json().get('answer')}")

if __name__ == "__main__":
    run_tests()

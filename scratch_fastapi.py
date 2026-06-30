import sys
import os
import asyncio

# Add backend to path so we can import from app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

from fastapi.testclient import TestClient
from app.main import app
from app.core.security import create_access_token

def test_fastapi():
    client = TestClient(app)
    
    # Generate a JWT for sirangisushank@gmail.com
    token = create_access_token({"sub": "sirangisushank@gmail.com"})
    
    response = client.get(
        "/api/emails/inbox",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

if __name__ == "__main__":
    test_fastapi()

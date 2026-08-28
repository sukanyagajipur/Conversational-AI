import os
import sys
import pytest

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


@pytest.fixture
def client():
    """Create Flask test client fixture."""
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    """Test GET /api/health endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert "primary_model" in data


def test_chat_empty_payload(client):
    """Test POST /api/chat with missing or invalid payload."""
    response = client.post("/api/chat", json={})
    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False


def test_chat_valid_message(client):
    """Test POST /api/chat with valid prompt."""
    response = client.post("/api/chat", json={"message": "Hello AI assistant"})
    assert response.status_code == 200
    data = response.get_json()
    assert "reply" in data
    assert len(data["reply"]) > 0


def test_chat_clear_endpoint(client):
    """Test POST /api/chat/clear endpoint."""
    response = client.post("/api/chat/clear", json={"session_id": "test_session_123"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True

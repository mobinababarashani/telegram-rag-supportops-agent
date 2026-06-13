from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_support_answer_placeholder() -> None:
    response = client.post(
        "/support/answer",
        json={
            "user_id": "test-user",
            "message": "How can I reset my password?",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert "answer" in data
    assert "confidence" in data
    assert "category" in data
    assert "urgency" in data
    assert "should_escalate" in data
    assert "sources" in data
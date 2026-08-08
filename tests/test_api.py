import pytest
from backend.app import create_app
from backend.config import Config

class TestConfig(Config):
    TESTING = True

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.test_client() as client:
        yield client

def test_api_health_endpoint(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["status"] == "ok"
    assert "metrics" in json_data

def test_api_get_alerts(client):
    response = client.get("/api/v1/alerts")
    assert response.status_code == 200
    json_data = response.get_json()
    assert "alerts" in json_data

def test_api_get_rules(client):
    response = client.get("/api/v1/rules")
    assert response.status_code == 200
    json_data = response.get_json()
    assert "rules" in json_data

def test_api_validate_rule(client):
    rule_str = 'alert tcp any any -> any 80 (msg:"Test Rule"; sid:1000099;)'
    response = client.post("/api/v1/rules/validate", json={"rule": rule_str})
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["valid"] is True

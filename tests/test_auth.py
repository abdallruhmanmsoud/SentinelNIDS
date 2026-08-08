import pytest
from backend.app import create_app
from backend.config import Config

class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test_secret"

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.test_client() as client:
        yield client

def test_login_page_renders(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Sentinel" in response.data

def test_successful_admin_login(client):
    response = client.post("/login", data={"username": "admin", "password": "admin123"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"SOC Executive Overview" in response.data or b"Dashboard" in response.data

def test_invalid_login(client):
    response = client.post("/login", data={"username": "admin", "password": "wrongpassword"}, follow_redirects=True)
    assert b"Invalid username or password" in response.data

def test_logout(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Authenticate SOC Session" in response.data or b"LOGIN" in response.data

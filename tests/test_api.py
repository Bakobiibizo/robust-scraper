from fastapi.testclient import TestClient
from robust_scraper.api import app

def test_health():
    assert TestClient(app).get("/healthz").json() == {"status": "ok"}


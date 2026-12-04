from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app, global_exception_handler

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to Personal Expense Tracker API"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code in [200, 503]


def test_global_exception_handler():
    test_app = FastAPI()
    test_app.add_exception_handler(Exception, global_exception_handler)

    @test_app.get("/raise")
    def raise_unexpected_error():
        raise RuntimeError("sensitive exception details")

    test_client = TestClient(test_app, raise_server_exceptions=False)
    response = test_client.get("/raise")

    assert response.status_code == 500
    assert response.json() == {
        "error": "Internal Server Error",
        "message": "Something went wrong",
    }

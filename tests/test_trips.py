from fastapi.testclient import TestClient

from app.main import app


def test_trip_list_route_is_registered():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "get" in response.json()["paths"]["/trip/all"]
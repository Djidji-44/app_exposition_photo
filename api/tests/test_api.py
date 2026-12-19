from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_endpoint() -> None:
    response = client.post(
        "/calculate",
        json={
            "ev": 10.0,
            "exposure_time_seconds": 1 / 125,
            "camera_compensation_ev": 0.0,
            "filter_name": "2",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["aperture_label"] == "f/2.8"
    assert payload["filter_name"] == "2"
    assert payload["offset_compensation"] == 0.0
    assert payload["total_compensation_ev"] == 0.0


def test_invalid_filter_returns_422() -> None:
    response = client.post(
        "/calculate",
        json={
            "ev": 10.0,
            "exposure_time_seconds": 1 / 125,
            "camera_compensation_ev": 0.0,
            "filter_name": "6",
        },
    )

    assert response.status_code == 422

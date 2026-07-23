from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image


def make_image(image_format: str = "PNG") -> BytesIO:
    stream = BytesIO()
    Image.new("RGB", (8, 8), color="navy").save(stream, format=image_format)
    stream.seek(0)
    return stream


def test_health_is_available_without_optional_keys(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
    assert response.get_json()["features"]["gemini_configured"] is False


def test_analyze_requires_an_image(client):
    response = client.post("/api/analyze", data={})
    assert response.status_code == 400
    assert response.get_json()["code"] == "validation_error"


def test_analyze_rejects_invalid_image(client):
    response = client.post(
        "/api/analyze",
        data={"image": (BytesIO(b"not-an-image"), "fake.jpg")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400


def test_analyze_rejects_empty_image(client):
    response = client.post(
        "/api/analyze",
        data={"image": (BytesIO(b""), "empty.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400


def test_valid_upload_uses_uuid_and_is_cleaned_if_gemini_missing(client, app):
    response = client.post(
        "/api/analyze",
        data={"image": (make_image(), "../../unsafe.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 503
    assert list(Path(app.config["UPLOAD_DIR"]).iterdir()) == []


def test_images_start_empty(client):
    response = client.get("/api/images")
    assert response.status_code == 200
    assert response.get_json() == []


def test_image_route_blocks_traversal(client):
    response = client.get("/api/images/..%2Fapp.py")
    assert response.status_code == 404


def test_weather_validates_coordinates_before_configuration(client):
    response = client.get("/api/weather?lat=999&lon=139")
    assert response.status_code == 400


def test_weather_missing_key_is_feature_error(client):
    response = client.get("/api/weather?lat=35.6&lon=139.7")
    assert response.status_code == 503
    assert response.get_json()["code"] == "feature_not_configured"


def test_chat_validates_context_type(client):
    response = client.post(
        "/api/chat",
        json={"message": "相談", "context_type": "unknown"},
    )
    assert response.status_code == 400


def test_chat_missing_key_is_feature_error(client):
    response = client.post(
        "/api/chat",
        json={
            "message": "この服に合う靴は？",
            "context_type": "analysis",
            "context": {},
            "history": [],
        },
    )
    assert response.status_code == 503


def test_coordinate_requires_scene(client):
    response = client.post("/api/coordinate/suggest", json={})
    assert response.status_code == 400


def test_coordinate_returns_not_found_for_empty_closet(client):
    response = client.post(
        "/api/coordinate/suggest",
        json={"scene": "カジュアル", "temperature": 20},
    )
    assert response.status_code == 404


def test_coordinate_returns_registered_pair(client, app):
    closet = app.extensions["closet"]
    upper = closet.add(
        "a" * 32 + ".jpg",
        {
            "label": "シャツ",
            "color": "白",
            "temp_min": 10,
            "temp_max": 30,
            "weather": "晴れ",
            "scene": "カジュアル,通勤",
            "confidence": 90,
        },
    )
    lower = closet.add(
        "b" * 32 + ".png",
        {
            "label": "パンツ",
            "color": "紺",
            "temp_min": 5,
            "temp_max": 25,
            "weather": "晴れ",
            "scene": "カジュアル",
            "confidence": 88,
        },
    )
    response = client.post(
        "/api/coordinate/suggest",
        json={"scene": "カジュアル", "temperature": 20},
    )
    assert response.status_code == 200
    assert response.get_json()["upper"]["filename"] == upper["filename"]
    assert response.get_json()["lower"]["filename"] == lower["filename"]

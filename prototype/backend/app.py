from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from services.closet_service import ClosetRepository, CoordinateService
from services.errors import ApiError, ValidationError
from services.gemini_service import GeminiService
from services.image_service import ImageStore
from services.weather_service import WeatherService


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        MAX_CONTENT_LENGTH=8 * 1024 * 1024,
        DATA_DIR=BASE_DIR / "data",
        UPLOAD_DIR=BASE_DIR / "static" / "uploads",
        GEMINI_API_KEY=os.getenv("GEMINI_API_KEY", ""),
        GEMINI_MODEL=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        OPENWEATHER_API_KEY=os.getenv("OPENWEATHER_API_KEY", ""),
    )
    if test_config:
        app.config.update(test_config)

    data_dir = Path(app.config["DATA_DIR"])
    upload_dir = Path(app.config["UPLOAD_DIR"])
    data_dir.mkdir(parents=True, exist_ok=True)
    upload_dir.mkdir(parents=True, exist_ok=True)

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    image_store = ImageStore(
        upload_dir=upload_dir,
        max_bytes=int(app.config["MAX_CONTENT_LENGTH"]),
    )
    closet = ClosetRepository(data_dir / "closet.csv")
    gemini = GeminiService(
        api_key=str(app.config["GEMINI_API_KEY"]),
        model=str(app.config["GEMINI_MODEL"]),
    )
    coordinate_service = CoordinateService(closet)
    weather_service = WeatherService(str(app.config["OPENWEATHER_API_KEY"]))

    app.extensions["image_store"] = image_store
    app.extensions["closet"] = closet
    app.extensions["gemini"] = gemini
    app.extensions["coordinate_service"] = coordinate_service
    app.extensions["weather_service"] = weather_service

    @app.get("/health")
    def health() -> tuple[Any, int]:
        return (
            jsonify(
                {
                    "status": "ok",
                    "service": "weax-api",
                    "features": {
                        "gemini_configured": bool(app.config["GEMINI_API_KEY"]),
                        "weather_configured": bool(
                            app.config["OPENWEATHER_API_KEY"]
                        ),
                    },
                }
            ),
            200,
        )

    @app.post("/api/analyze")
    def analyze() -> tuple[Any, int]:
        saved_filename: str | None = None
        created_upload = False

        if request.is_json:
            payload = request.get_json(silent=True) or {}
            filename = payload.get("filename")
            if not isinstance(filename, str) or not filename:
                raise ValidationError("filename is required.")
            image_path = image_store.resolve_existing(filename)
            saved_filename = image_path.name
            existing = closet.find_by_filename(saved_filename)
            if existing:
                return jsonify(_analysis_response(existing)), 200
        else:
            uploaded = request.files.get("image")
            if uploaded is None:
                raise ValidationError("image is required.")
            image_path = image_store.save_upload(uploaded)
            saved_filename = image_path.name
            created_upload = True

        try:
            analysis = gemini.analyze_image(image_path)
            record = closet.add(saved_filename, analysis)
        except Exception:
            if created_upload and saved_filename:
                image_store.remove(saved_filename)
            raise

        return jsonify(_analysis_response(record)), 201

    @app.get("/api/images")
    def images() -> tuple[Any, int]:
        items = []
        for record in closet.list_all():
            filename = record["filename"]
            if image_store.exists(filename):
                items.append(
                    {
                        **record,
                        "name": filename,
                        "image_url": f"/api/images/{filename}",
                    }
                )
        return jsonify(items), 200

    @app.get("/api/images/<path:filename>")
    def image(filename: str):
        image_path = image_store.resolve_existing(filename)
        return send_from_directory(
            image_store.upload_dir,
            image_path.name,
            conditional=True,
        )

    @app.post("/api/coordinate/suggest")
    def suggest_coordinate() -> tuple[Any, int]:
        payload = request.get_json(silent=True) or {}
        scene = payload.get("scene")
        temperature = payload.get("temperature")
        if not isinstance(scene, str) or not scene.strip():
            raise ValidationError("scene is required.")
        result = coordinate_service.suggest(scene, temperature)
        for key in ("upper", "lower"):
            result[key]["image_url"] = f"/api/images/{result[key]['filename']}"
        return jsonify(result), 200

    @app.get("/api/weather")
    def weather() -> tuple[Any, int]:
        latitude = _parse_coordinate(request.args.get("lat"), "lat", -90, 90)
        longitude = _parse_coordinate(request.args.get("lon"), "lon", -180, 180)
        return jsonify(weather_service.current(latitude, longitude)), 200

    @app.post("/api/chat")
    def chat() -> tuple[Any, int]:
        payload = request.get_json(silent=True) or {}
        message = payload.get("message")
        context_type = payload.get("context_type")
        context = payload.get("context", {})
        history = payload.get("history", [])

        if not isinstance(message, str) or not message.strip():
            raise ValidationError("message is required.")
        if len(message) > 1000:
            raise ValidationError("message must be 1000 characters or fewer.")
        if context_type not in {"analysis", "coordinate"}:
            raise ValidationError(
                "context_type must be analysis or coordinate."
            )
        if not isinstance(context, dict) or not isinstance(history, list):
            raise ValidationError("context and history have invalid formats.")

        reply = gemini.chat(
            message=message.strip(),
            context_type=context_type,
            context=context,
            history=history[-10:],
        )
        return jsonify({"reply": reply}), 200

    @app.errorhandler(ApiError)
    def handle_api_error(error: ApiError) -> tuple[Any, int]:
        return (
            jsonify({"error": error.public_message, "code": error.code}),
            error.status_code,
        )

    @app.errorhandler(413)
    def handle_too_large(_error: Exception) -> tuple[Any, int]:
        return (
            jsonify(
                {
                    "error": "Image is too large. Maximum size is 8 MB.",
                    "code": "image_too_large",
                }
            ),
            413,
        )

    @app.errorhandler(404)
    def handle_not_found(_error: Exception) -> tuple[Any, int]:
        return (
            jsonify({"error": "Endpoint not found.", "code": "not_found"}),
            404,
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(_error: Exception) -> tuple[Any, int]:
        return (
            jsonify(
                {
                    "error": "Method not allowed for this endpoint.",
                    "code": "method_not_allowed",
                }
            ),
            405,
        )

    @app.errorhandler(Exception)
    def handle_unexpected(error: Exception) -> tuple[Any, int]:
        app.logger.exception("Unhandled API error", exc_info=error)
        return (
            jsonify(
                {
                    "error": "An unexpected server error occurred.",
                    "code": "internal_error",
                }
            ),
            500,
        )

    return app


def _analysis_response(record: dict[str, Any]) -> dict[str, Any]:
    return {
        **record,
        "image_url": f"/api/images/{record['filename']}",
    }


def _parse_coordinate(
    raw_value: str | None,
    name: str,
    minimum: float,
    maximum: float,
) -> float:
    try:
        value = float(raw_value) if raw_value is not None else None
    except ValueError as error:
        raise ValidationError(f"{name} must be a number.") from error
    if value is None or not minimum <= value <= maximum:
        raise ValidationError(
            f"{name} must be between {minimum} and {maximum}."
        )
    return value


app = create_app()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))

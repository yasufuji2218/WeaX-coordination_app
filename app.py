"""ファッションアイテム分析Webアプリ。"""

from __future__ import annotations

import logging
import os
from typing import Protocol

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from fashion_service import FashionServiceError, GeminiFashionService

load_dotenv()

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


class FashionService(Protocol):
    def process(self, image_bytes: bytes, generate_images: bool = True) -> dict: ...


def _env_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def create_app(service: FashionService | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES

    configured_service = service
    service_error: str | None = None

    if configured_service is None:
        try:
            configured_service = GeminiFashionService.from_env()
        except Exception as exc:
            service_error = str(exc)
            logger.warning("Geminiサービスを初期化できませんでした: %s", exc)

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            api_configured=configured_service is not None,
            image_generation_default=_env_flag("GENERATE_ITEM_IMAGES", True),
        )

    @app.get("/health")
    def health():
        status_code = 200 if configured_service is not None else 503
        return (
            jsonify(
                {
                    "status": "ok" if configured_service is not None else "configuration_error",
                    "api_configured": configured_service is not None,
                }
            ),
            status_code,
        )

    @app.post("/process_image")
    def process_image():
        if configured_service is None:
            return jsonify({"error": service_error or "Gemini APIが設定されていません。"}), 503

        uploaded_file = request.files.get("file")
        if uploaded_file is None or uploaded_file.filename == "":
            return jsonify({"error": "画像ファイルを選択してください。"}), 400

        if uploaded_file.mimetype not in ALLOWED_MIME_TYPES:
            return jsonify({"error": "JPEG、PNG、WebP形式の画像を選択してください。"}), 400

        image_bytes = uploaded_file.read()
        if not image_bytes:
            return jsonify({"error": "画像ファイルが空です。"}), 400

        generate_images = request.form.get("generate_images", "true").lower() == "true"

        try:
            result = configured_service.process(image_bytes, generate_images=generate_images)
            return jsonify(result)
        except FashionServiceError as exc:
            logger.warning("画像処理に失敗しました: %s", exc)
            return jsonify({"error": str(exc)}), 502
        except Exception:
            logger.exception("予期しないサーバーエラー")
            return jsonify({"error": "サーバー内部で予期しないエラーが発生しました。"}), 500

    @app.errorhandler(413)
    def file_too_large(_error):
        return jsonify({"error": "画像サイズは10MB以下にしてください。"}), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=_env_flag("FLASK_DEBUG", False),
    )

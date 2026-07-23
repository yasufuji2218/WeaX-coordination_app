from __future__ import annotations

import json
import mimetypes
from pathlib import Path
from typing import Any

from flask import current_app

from .errors import ConfigurationError, UpstreamServiceError, ValidationError


ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "label": {
            "type": "string",
            "enum": [
                "Tシャツ",
                "シャツ",
                "ブラウス",
                "ニット",
                "パーカー",
                "ジャケット",
                "コート",
                "パンツ",
                "ジーンズ",
                "スカート",
                "ショートパンツ",
                "トップス",
                "ボトムス",
            ],
        },
        "color": {"type": "string"},
        "temp_min": {"type": "number"},
        "temp_max": {"type": "number"},
        "weather": {"type": "string"},
        "scene": {"type": "string"},
        "confidence": {"type": "number"},
    },
    "required": [
        "label",
        "color",
        "temp_min",
        "temp_max",
        "weather",
        "scene",
        "confidence",
    ],
    "additionalProperties": False,
}


class GeminiService:
    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key.strip()
        self.model = model.strip() or "gemini-2.5-flash"

    def analyze_image(self, image_path: Path) -> dict[str, Any]:
        client, types = self._client()
        mime_type = mimetypes.guess_type(image_path.name)[0] or "image/jpeg"
        prompt = (
            "画像内の主要な衣類1点を日本語で分類してください。"
            "色、快適に着られる最低・最高気温（摂氏）、適した天気、"
            "適したシーン（フォーマル, カジュアル, アウトドア, "
            "ビジネス, 通勤からカンマ区切り）、0〜100の信頼度を返してください。"
        )
        try:
            response = client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(
                        data=image_path.read_bytes(),
                        mime_type=mime_type,
                    ),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_json_schema=ANALYSIS_SCHEMA,
                ),
            )
            result = json.loads(response.text)
        except Exception as error:
            current_app.logger.warning(
                "Gemini image analysis failed",
                exc_info=error,
            )
            raise UpstreamServiceError(
                "The clothing analysis service is temporarily unavailable."
            ) from error

        self._validate_analysis(result)
        return result

    def chat(
        self,
        message: str,
        context_type: str,
        context: dict[str, Any],
        history: list[Any],
    ) -> str:
        client, types = self._client()
        safe_history = []
        for item in history:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            text = item.get("text")
            if role in {"user", "model"} and isinstance(text, str):
                safe_history.append(f"{role}: {text[:1000]}")

        prompt = (
            "あなたは親しみやすいプロのスタイリストです。"
            "提示されたデータだけを前提に、日本語で簡潔かつ実用的に答えてください。\n"
            f"相談種別: {context_type}\n"
            f"コンテキスト: {json.dumps(context, ensure_ascii=False)[:4000]}\n"
            f"会話履歴:\n{chr(10).join(safe_history)}\n"
            f"ユーザー: {message}"
        )
        try:
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "安全で押しつけのない服装アドバイスを返してください。"
                    )
                ),
            )
            reply = (response.text or "").strip()
        except Exception as error:
            current_app.logger.warning("Gemini chat failed", exc_info=error)
            raise UpstreamServiceError(
                "The styling chat service is temporarily unavailable."
            ) from error
        if not reply:
            raise UpstreamServiceError(
                "The styling chat service returned an empty response."
            )
        return reply

    def _client(self):
        if not self.api_key:
            raise ConfigurationError(
                "Gemini is not configured for this environment."
            )
        try:
            from google import genai
            from google.genai import types
        except ImportError as error:
            raise ConfigurationError(
                "Gemini support is not installed on this server."
            ) from error
        return genai.Client(api_key=self.api_key), types

    @staticmethod
    def _validate_analysis(result: Any) -> None:
        if not isinstance(result, dict):
            raise UpstreamServiceError(
                "The clothing analysis returned an invalid response."
            )
        missing = set(ANALYSIS_SCHEMA["required"]) - result.keys()
        if missing:
            raise UpstreamServiceError(
                "The clothing analysis returned an incomplete response."
            )
        try:
            confidence = float(result["confidence"])
        except (TypeError, ValueError) as error:
            raise UpstreamServiceError(
                "The clothing analysis returned an invalid response."
            ) from error
        if not 0 <= confidence <= 100:
            raise ValidationError("Analysis confidence is outside the valid range.")

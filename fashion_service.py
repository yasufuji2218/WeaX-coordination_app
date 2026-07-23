"""Geminiを使ったファッションアイテム分析・画像生成処理。"""

from __future__ import annotations

import base64
import binascii
import io
import json
import os
from dataclasses import dataclass
from typing import Any, Final

from google import genai
from PIL import Image, UnidentifiedImageError

ITEM_KEYS: Final[tuple[str, ...]] = (
    "upper_body_clothing",
    "lower_body_clothing",
    "footwear",
    "accessories",
    "bags",
)
SUPPORTED_IMAGE_FORMATS: Final[set[str]] = {"JPEG", "PNG", "WEBP"}
IMAGE_MIME_TYPES: Final[dict[str, str]] = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}
MAX_IMAGE_PIXELS: Final[int] = 20_000_000

ITEM_LABELS: Final[dict[str, str]] = {
    "upper_body_clothing": "上半身の衣類",
    "lower_body_clothing": "下半身の衣類",
    "footwear": "履物",
    "accessories": "アクセサリー",
    "bags": "鞄類",
}

ITEM_DETAILS_SCHEMA: Final[dict] = {
    "type": "object",
    "properties": {
        key: {
            "type": "string",
            "description": f"画像内で確認できる{ITEM_LABELS[key]}の詳細。確認できない場合は「なし」。",
        }
        for key in ITEM_KEYS
    },
    "required": list(ITEM_KEYS),
    "additionalProperties": False,
}

VISION_PROMPT: Final[str] = """
画像に写っている人物が着用または所持しているファッションアイテムを分析してください。
各項目には、色、素材、形状、シルエット、柄、スタイルなど、商品画像を再現するために必要な特徴を日本語で具体的に記述してください。
ブランド名はロゴ等から明確に判別できる場合のみ記述し、推測しないでください。
画像内で確認できない項目は必ず「なし」としてください。
""".strip()

STYLE_PROMPT: Final[str] = (
    "白背景の商品写真として、対象アイテムを1点だけ中央に配置してください。"
    "人物、マネキン、文字、ロゴ、透かし、余分な小物は含めず、全体が切れないようにしてください。"
    "高品質で写実的なECサイト向けの商品写真にしてください。"
)


class FashionServiceError(RuntimeError):
    """Gemini API処理に失敗した場合の例外。"""


class ImageValidationError(FashionServiceError):
    """利用者が指定した画像を安全に処理できない場合の例外。"""


@dataclass(frozen=True)
class GeneratedImage:
    """フロントエンドへ返す生成画像。"""

    mime_type: str
    base64_data: str

    def to_dict(self) -> dict[str, str]:
        return {"mime_type": self.mime_type, "data": self.base64_data}


class GeminiFashionService:
    """画像分析とアイテム画像生成を担当するサービス。"""

    def __init__(
        self,
        api_key: str,
        vision_model: str = "gemini-2.5-flash",
        image_model: str = "gemini-3.1-flash-image",
        *,
        client: Any | None = None,
    ) -> None:
        normalized_api_key = api_key.strip()
        if not normalized_api_key or normalized_api_key.lower() == "your_api_key_here":
            raise ValueError("GEMINI_API_KEY が設定されていません。")

        self.client = (
            client if client is not None else genai.Client(api_key=normalized_api_key)
        )
        self.vision_model = vision_model
        self.image_model = image_model

    @classmethod
    def from_env(cls) -> "GeminiFashionService":
        return cls(
            api_key=os.getenv("GEMINI_API_KEY", ""),
            vision_model=os.getenv("GEMINI_VISION_MODEL", "gemini-2.5-flash"),
            image_model=os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image"),
        )

    @staticmethod
    def _load_image(image_bytes: bytes) -> Image.Image:
        if not image_bytes:
            raise ImageValidationError("画像データが空です。")

        try:
            with Image.open(io.BytesIO(image_bytes)) as image:
                if image.format not in SUPPORTED_IMAGE_FORMATS:
                    raise ImageValidationError("JPEG、PNG、WebP形式の画像を選択してください。")
                image.verify()

            with Image.open(io.BytesIO(image_bytes)) as image:
                image.load()
                if image.width * image.height > MAX_IMAGE_PIXELS:
                    raise ImageValidationError(
                        "画像の解像度が大きすぎます。2000万画素以下にしてください。"
                    )
                return image.convert("RGB")
        except ImageValidationError:
            raise
        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            Image.DecompressionBombError,
        ) as exc:
            raise ImageValidationError("対応していない、または壊れた画像です。") from exc

    def extract_item_details(self, image_bytes: bytes) -> dict[str, str]:
        image = self._load_image(image_bytes)

        try:
            response = self.client.models.generate_content(
                model=self.vision_model,
                contents=[VISION_PROMPT, image],
                config={
                    "response_mime_type": "application/json",
                    "response_json_schema": ITEM_DETAILS_SCHEMA,
                },
            )
            raw_text = response.text or ""
            parsed = json.loads(raw_text)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            raise FashionServiceError("分析結果をJSONとして読み取れませんでした。") from exc
        except Exception as exc:
            raise FashionServiceError("画像分析APIの呼び出しに失敗しました。") from exc

        if not isinstance(parsed, dict):
            raise FashionServiceError("画像分析APIから不正な形式の応答を受け取りました。")

        details: dict[str, str] = {}
        for key in ITEM_KEYS:
            value = parsed.get(key, "なし")
            details[key] = value.strip() if isinstance(value, str) and value.strip() else "なし"
        return details

    def generate_item_image(
        self,
        category: str,
        description: str,
    ) -> GeneratedImage | None:
        if not description or description.strip() == "なし":
            return None

        prompt = f"{category}: {description}\n{STYLE_PROMPT}"

        try:
            response = self.client.models.generate_content(
                model=self.image_model,
                contents=[prompt],
            )
        except Exception as exc:
            raise FashionServiceError(f"{category}の画像生成API呼び出しに失敗しました。") from exc

        try:
            parts = response.parts or []
        except Exception as exc:
            raise FashionServiceError(f"{category}の画像生成API応答が不正です。") from exc

        for part in parts:
            try:
                inline_data = getattr(part, "inline_data", None)
                data = getattr(inline_data, "data", None)
            except Exception as exc:
                raise FashionServiceError(f"{category}の画像生成API応答が不正です。") from exc

            if data is None:
                continue

            if isinstance(data, str):
                try:
                    image_bytes = base64.b64decode(data, validate=True)
                except (binascii.Error, ValueError) as exc:
                    raise FashionServiceError("生成画像のデコードに失敗しました。") from exc
            else:
                try:
                    image_bytes = bytes(data)
                except (TypeError, ValueError) as exc:
                    raise FashionServiceError("生成画像のデコードに失敗しました。") from exc

            try:
                self._load_image(image_bytes)
                with Image.open(io.BytesIO(image_bytes)) as generated_image:
                    generated_format = generated_image.format
            except ImageValidationError as exc:
                raise FashionServiceError("生成画像データが不正です。") from exc

            mime_type = IMAGE_MIME_TYPES.get(generated_format, "image/png")

            return GeneratedImage(
                mime_type=mime_type,
                base64_data=base64.b64encode(image_bytes).decode("ascii"),
            )

        raise FashionServiceError(f"{category}の画像がAPI応答に含まれていませんでした。")

    def process(self, image_bytes: bytes, generate_images: bool = True) -> dict:
        details = self.extract_item_details(image_bytes)
        generated_images: dict[str, dict[str, str]] = {}
        generation_errors: dict[str, str] = {}

        if generate_images:
            for key in ITEM_KEYS:
                description = details[key]
                if description == "なし":
                    continue

                try:
                    generated = self.generate_item_image(ITEM_LABELS[key], description)
                    if generated is not None:
                        generated_images[key] = generated.to_dict()
                except FashionServiceError as exc:
                    generation_errors[key] = str(exc)

        return {
            "status": "success",
            "extracted_details": details,
            "generated_images": generated_images,
            "generation_errors": generation_errors,
        }

"""Geminiを使ったファッションアイテム分析・画像生成処理。"""

from __future__ import annotations

import base64
import io
import json
import os
from dataclasses import dataclass
from typing import Final

from google import genai
from PIL import Image, UnidentifiedImageError

ITEM_KEYS: Final[tuple[str, ...]] = (
    "upper_body_clothing",
    "lower_body_clothing",
    "footwear",
    "accessories",
    "bags",
)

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
    ) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY が設定されていません。")

        self.client = genai.Client(api_key=api_key)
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
            raise FashionServiceError("画像データが空です。")

        try:
            image = Image.open(io.BytesIO(image_bytes))
            image.verify()
            image = Image.open(io.BytesIO(image_bytes))
            image.load()
            if image.width * image.height > 20_000_000:
                raise FashionServiceError("画像の解像度が大きすぎます。2000万画素以下にしてください。")
            return image.convert("RGB")
        except FashionServiceError:
            raise
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise FashionServiceError("対応していない、または壊れた画像です。") from exc

    def extract_item_details(self, image_bytes: bytes) -> dict[str, str]:
        image = self._load_image(image_bytes)

        try:
            response = self.client.models.generate_content(
                model=self.vision_model,
                contents=[VISION_PROMPT, image],
                config={
                    "response_format": {
                        "text": {
                            "mime_type": "application/json",
                            "schema": ITEM_DETAILS_SCHEMA,
                        }
                    }
                },
            )
            raw_text = response.text or ""
            parsed = json.loads(raw_text)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            raise FashionServiceError("分析結果をJSONとして読み取れませんでした。") from exc
        except Exception as exc:
            raise FashionServiceError("画像分析APIの呼び出しに失敗しました。") from exc

        details: dict[str, str] = {}
        for key in ITEM_KEYS:
            value = parsed.get(key, "なし")
            details[key] = value.strip() if isinstance(value, str) and value.strip() else "なし"
        return details

    def generate_item_image(self, category: str, description: str) -> GeneratedImage | None:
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

        for part in response.parts or []:
            inline_data = getattr(part, "inline_data", None)
            if inline_data is None or inline_data.data is None:
                continue

            data = inline_data.data
            if isinstance(data, str):
                try:
                    image_bytes = base64.b64decode(data)
                except ValueError as exc:
                    raise FashionServiceError("生成画像のデコードに失敗しました。") from exc
            else:
                image_bytes = bytes(data)

            return GeneratedImage(
                mime_type=inline_data.mime_type or "image/png",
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

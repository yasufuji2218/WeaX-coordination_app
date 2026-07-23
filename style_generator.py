"""フォルダ内の画像1枚をCLIで分析する補助スクリプト。"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from dotenv import load_dotenv

from fashion_service import FashionServiceError, GeminiFashionService, ITEM_LABELS

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MIME_EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="画像からファッションアイテムを抽出します。")
    parser.add_argument("image", type=Path, help="分析対象画像のパス")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="生成画像と分析JSONの保存先（既定: outputs）",
    )
    parser.add_argument(
        "--analysis-only",
        action="store_true",
        help="アイテム画像を生成せず、分析結果のみ保存します。",
    )
    return parser.parse_args()


def main() -> int:
    load_dotenv()
    args = parse_args()

    if not args.image.is_file():
        print(f"エラー: 画像が見つかりません: {args.image}")
        return 1
    if args.image.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print("エラー: JPEG、PNG、WebP形式を指定してください。")
        return 1

    try:
        file_size = args.image.stat().st_size
        if file_size == 0:
            print("エラー: 画像ファイルが空です。")
            return 1
        if file_size > MAX_UPLOAD_BYTES:
            print("エラー: 画像サイズは10MB以下にしてください。")
            return 1

        image_bytes = args.image.read_bytes()
        service = GeminiFashionService.from_env()
        result = service.process(image_bytes, generate_images=not args.analysis_only)
    except ValueError:
        print("エラー: GEMINI_API_KEY が設定されていません。")
        return 1
    except FashionServiceError as exc:
        print(f"エラー: {exc}")
        return 1
    except OSError:
        print("エラー: 画像ファイルを読み込めませんでした。")
        return 1
    except Exception:
        print("エラー: Geminiサービスを初期化できませんでした。")
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    analysis_path = args.output_dir / "analysis.json"
    analysis_path.write_text(
        json.dumps(result["extracted_details"], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"分析結果: {analysis_path}")

    for key, image_data in result["generated_images"].items():
        extension = MIME_EXTENSIONS.get(image_data["mime_type"], ".png")
        output_path = args.output_dir / f"{key}{extension}"
        output_path.write_bytes(base64.b64decode(image_data["data"]))
        print(f"{ITEM_LABELS[key]}: {output_path}")

    for key, message in result["generation_errors"].items():
        print(f"画像生成失敗 ({ITEM_LABELS.get(key, key)}): {message}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

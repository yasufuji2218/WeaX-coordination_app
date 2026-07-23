from __future__ import annotations

import csv
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .errors import NotFoundError, ValidationError


FIELDNAMES = [
    "filename",
    "label",
    "color",
    "temp_min",
    "temp_max",
    "weather",
    "scene",
    "confidence",
    "created_at",
]

UPPER_LABELS = {
    "Tシャツ",
    "シャツ",
    "ブラウス",
    "ニット",
    "パーカー",
    "ジャケット",
    "コート",
    "トップス",
}
LOWER_LABELS = {
    "パンツ",
    "ジーンズ",
    "スカート",
    "ショートパンツ",
    "ボトムス",
}
SCENES = {"フォーマル", "カジュアル", "アウトドア", "ビジネス", "通勤"}


class ClosetRepository:
    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path
        self._lock = threading.Lock()

    def add(self, filename: str, analysis: dict[str, Any]) -> dict[str, Any]:
        record = {
            "filename": filename,
            "label": str(analysis["label"]),
            "color": str(analysis["color"]),
            "temp_min": _as_float(analysis["temp_min"], "temp_min"),
            "temp_max": _as_float(analysis["temp_max"], "temp_max"),
            "weather": str(analysis["weather"]),
            "scene": str(analysis["scene"]),
            "confidence": _as_float(analysis["confidence"], "confidence"),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        if record["temp_min"] > record["temp_max"]:
            raise ValidationError("Analysis returned an invalid temperature range.")

        with self._lock:
            file_exists = self.csv_path.exists() and self.csv_path.stat().st_size > 0
            self.csv_path.parent.mkdir(parents=True, exist_ok=True)
            with self.csv_path.open("a", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
                if not file_exists:
                    writer.writeheader()
                writer.writerow(record)
        return record

    def list_all(self) -> list[dict[str, Any]]:
        if not self.csv_path.exists():
            return []
        with self._lock:
            with self.csv_path.open(newline="", encoding="utf-8") as stream:
                return [_deserialize(row) for row in csv.DictReader(stream)]

    def find_by_filename(self, filename: str) -> dict[str, Any] | None:
        for record in reversed(self.list_all()):
            if record["filename"] == filename:
                return record
        return None


class CoordinateService:
    def __init__(self, repository: ClosetRepository) -> None:
        self.repository = repository

    def suggest(
        self,
        scene: str,
        temperature: Any,
    ) -> dict[str, Any]:
        normalized_scene = scene.strip()
        if normalized_scene not in SCENES:
            raise ValidationError("scene is not supported.")
        if temperature is None:
            current_temperature = 20.0
        else:
            current_temperature = _as_float(temperature, "temperature")
            if not -50 <= current_temperature <= 60:
                raise ValidationError("temperature is outside the supported range.")

        eligible = [
            record
            for record in self.repository.list_all()
            if record["temp_min"] <= current_temperature <= record["temp_max"]
            and _scene_matches(record["scene"], normalized_scene)
        ]
        upper = next(
            (item for item in reversed(eligible) if item["label"] in UPPER_LABELS),
            None,
        )
        lower = next(
            (item for item in reversed(eligible) if item["label"] in LOWER_LABELS),
            None,
        )
        if not upper or not lower:
            raise NotFoundError(
                "No matching upper-and-lower combination is registered yet."
            )

        return {
            "upper": upper,
            "lower": lower,
            "temperature": current_temperature,
            "scene": normalized_scene,
        }


def _as_float(value: Any, name: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{name} must be a number.") from error


def _deserialize(row: dict[str, str]) -> dict[str, Any]:
    return {
        **row,
        "temp_min": float(row["temp_min"]),
        "temp_max": float(row["temp_max"]),
        "confidence": float(row["confidence"]),
    }


def _scene_matches(record_scenes: str, requested_scene: str) -> bool:
    scenes = {part.strip() for part in record_scenes.replace("、", ",").split(",")}
    return requested_scene in scenes or "すべて" in scenes

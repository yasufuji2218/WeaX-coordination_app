from __future__ import annotations

import re
import warnings
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from flask import current_app
from PIL import Image, UnidentifiedImageError
from werkzeug.datastructures import FileStorage

from .errors import NotFoundError, ValidationError


SAFE_FILENAME = re.compile(r"^[0-9a-f]{32}\.(?:jpg|png|webp)$")
FORMAT_EXTENSION = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}
MAX_IMAGE_PIXELS = 25_000_000


class ImageStore:
    def __init__(self, upload_dir: Path, max_bytes: int) -> None:
        self.upload_dir = upload_dir.resolve()
        self.max_bytes = max_bytes

    def save_upload(self, uploaded: FileStorage) -> Path:
        data = uploaded.stream.read(self.max_bytes + 1)
        if not data:
            raise ValidationError("The uploaded image is empty.")
        if len(data) > self.max_bytes:
            raise ValidationError("Image is too large. Maximum size is 8 MB.")

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(BytesIO(data)) as image:
                    if image.width * image.height > MAX_IMAGE_PIXELS:
                        raise ValidationError(
                            "Image dimensions are too large."
                        )
                    image.verify()
                    image_format = image.format
        except ValidationError:
            raise
        except (
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
            UnidentifiedImageError,
            OSError,
            SyntaxError,
            ValueError,
        ) as error:
            raise ValidationError(
                "Only valid JPEG, PNG, or WebP images are accepted."
            ) from error

        extension = FORMAT_EXTENSION.get(image_format or "")
        if extension is None:
            raise ValidationError(
                "Only valid JPEG, PNG, or WebP images are accepted."
            )

        filename = f"{uuid4().hex}{extension}"
        destination = self.upload_dir / filename
        destination.write_bytes(data)
        return destination

    def resolve_existing(self, filename: str) -> Path:
        if not SAFE_FILENAME.fullmatch(filename):
            raise NotFoundError("Image not found.")
        candidate = (self.upload_dir / filename).resolve()
        if candidate.parent != self.upload_dir or not candidate.is_file():
            raise NotFoundError("Image not found.")
        return candidate

    def exists(self, filename: str) -> bool:
        try:
            self.resolve_existing(filename)
        except NotFoundError:
            return False
        return True

    def remove(self, filename: str) -> None:
        try:
            self.resolve_existing(filename).unlink(missing_ok=True)
        except NotFoundError:
            current_app.logger.info("Upload cleanup skipped for missing file")

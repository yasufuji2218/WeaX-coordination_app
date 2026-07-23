import json
import os
import unittest
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import patch

from google.genai import types
from PIL import Image

import app as app_module
from app import MAX_UPLOAD_BYTES, create_app
from fashion_service import FashionServiceError, GeminiFashionService


class FakeService:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.calls: list[tuple[bytes, bool]] = []

    def process(self, image_bytes: bytes, generate_images: bool = True) -> dict:
        self.calls.append((image_bytes, generate_images))
        if self.error is not None:
            raise self.error
        return {
            "status": "success",
            "extracted_details": {
                "upper_body_clothing": "黒いジャケット",
                "lower_body_clothing": "なし",
                "footwear": "白いスニーカー",
                "accessories": "なし",
                "bags": "なし",
            },
            "generated_images": {},
            "generation_errors": {},
        }


class QueueModels:
    def __init__(self, *responses: object) -> None:
        self.responses = list(responses)
        self.calls: list[dict] = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def make_png_bytes() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (10, 10), "white").save(buffer, "PNG")
    return buffer.getvalue()


def make_gif_bytes() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (10, 10), "white").save(buffer, "GIF")
    return buffer.getvalue()


def make_upload() -> BytesIO:
    return BytesIO(make_png_bytes())


def analysis_response() -> SimpleNamespace:
    return SimpleNamespace(
        text=json.dumps(
            {
                "upper_body_clothing": "黒いジャケット",
                "lower_body_clothing": "なし",
                "footwear": "なし",
                "accessories": "なし",
                "bags": "なし",
            }
        )
    )


def image_response(data: bytes | str | None = None) -> SimpleNamespace:
    inline_data = SimpleNamespace(
        data=make_png_bytes() if data is None else data,
        mime_type="image/png",
    )
    return SimpleNamespace(parts=[SimpleNamespace(inline_data=inline_data)])


class AppTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.service = FakeService()
        self.client = create_app(self.service).test_client()

    def test_index_is_available(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Coordinate Insight", response.get_data(as_text=True))

    def test_health_check_is_available(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"api_configured": True, "status": "ok"})

    def test_health_check_does_not_fail_without_api_configuration(self) -> None:
        internal_detail = "INTERNAL_CONFIGURATION_DETAIL"
        with patch.object(
            app_module.GeminiFashionService,
            "from_env",
            side_effect=RuntimeError(internal_detail),
        ), self.assertLogs(app_module.logger, level="WARNING") as captured:
            client = create_app().test_client()

        response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["api_configured"])
        self.assertNotIn(internal_detail, " ".join(captured.output))

        page = client.get("/")
        page_body = page.get_data(as_text=True)
        self.assertEqual(page.status_code, 200)
        self.assertIn("GEMINI_API_KEY", page_body)
        self.assertIn('id="analyzeButton"', page_body)
        self.assertIn("disabled", page_body)

    def test_process_image_requires_file(self) -> None:
        response = self.client.post("/process_image")
        self.assertEqual(response.status_code, 400)
        self.assertIn("選択", response.get_json()["error"])

    def test_process_image_rejects_empty_file(self) -> None:
        response = self.client.post(
            "/process_image",
            data={"file": (BytesIO(), "empty.png", "image/png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("空", response.get_json()["error"])

    def test_process_image_rejects_unsupported_extension(self) -> None:
        response = self.client.post(
            "/process_image",
            data={"file": (make_upload(), "sample.gif", "image/gif")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("JPEG", response.get_json()["error"])

    def test_process_image_rejects_unsupported_mime_type(self) -> None:
        response = self.client.post(
            "/process_image",
            data={"file": (make_upload(), "sample.png", "application/octet-stream")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)

    def test_process_image_rejects_oversized_file(self) -> None:
        response = self.client.post(
            "/process_image",
            data={
                "file": (
                    BytesIO(b"x" * (MAX_UPLOAD_BYTES + 1)),
                    "large.png",
                    "image/png",
                )
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 413)
        self.assertIn("10MB", response.get_json()["error"])

    def test_process_image_rejects_corrupted_image(self) -> None:
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=QueueModels()),
        )
        client = create_app(service).test_client()
        response = client.post(
            "/process_image",
            data={"file": (BytesIO(b"not an image"), "broken.png", "image/png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("壊れた画像", response.get_json()["error"])

    def test_process_image_rejects_disguised_unsupported_image(self) -> None:
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=QueueModels()),
        )
        client = create_app(service).test_client()
        response = client.post(
            "/process_image",
            data={
                "file": (
                    BytesIO(make_gif_bytes()),
                    "disguised.png",
                    "image/png",
                )
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("JPEG", response.get_json()["error"])

    def test_process_image_returns_analysis(self) -> None:
        response = self.client.post(
            "/process_image",
            data={"file": (make_upload(), "sample.png"), "generate_images": "false"},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["extracted_details"]["footwear"],
            "白いスニーカー",
        )
        self.assertFalse(self.service.calls[0][1])

    def test_missing_api_key_returns_safe_error(self) -> None:
        internal_detail = "INTERNAL_CONFIGURATION_DETAIL"
        with patch.object(
            app_module.GeminiFashionService,
            "from_env",
            side_effect=RuntimeError(internal_detail),
        ):
            client = create_app().test_client()

        response = client.post("/process_image")
        body = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 503)
        self.assertIn("GEMINI_API_KEY", body)
        self.assertNotIn(internal_detail, body)

    def test_service_reads_api_key_from_environment(self) -> None:
        fake_client = SimpleNamespace(models=QueueModels())
        fake_key = "test-" + "credential"
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": fake_key,
                "GEMINI_VISION_MODEL": "vision-test-model",
                "GEMINI_IMAGE_MODEL": "image-test-model",
            },
            clear=False,
        ), patch("fashion_service.genai.Client", return_value=fake_client) as client_factory:
            service = GeminiFashionService.from_env()

        client_factory.assert_called_once_with(api_key=fake_key)
        self.assertEqual(service.vision_model, "vision-test-model")
        self.assertEqual(service.image_model, "image-test-model")

    def test_service_rejects_missing_api_key_before_client_creation(self) -> None:
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=False), patch(
            "fashion_service.genai.Client"
        ) as client_factory:
            with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
                GeminiFashionService.from_env()
        client_factory.assert_not_called()

    def test_gemini_service_mocked_success(self) -> None:
        models = QueueModels(analysis_response(), image_response())
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=models),
        )

        result = service.process(make_png_bytes(), generate_images=True)

        self.assertEqual(result["status"], "success")
        self.assertIn("upper_body_clothing", result["generated_images"])
        self.assertEqual(len(models.calls), 2)
        self.assertEqual(
            models.calls[0]["config"]["response_mime_type"],
            "application/json",
        )
        self.assertIn("properties", models.calls[0]["config"]["response_json_schema"])
        types.GenerateContentConfig(**models.calls[0]["config"])
        self.assertIsInstance(models.calls[0]["contents"][1], Image.Image)

    def test_gemini_service_mocked_api_error_is_sanitized(self) -> None:
        internal_detail = "INTERNAL_API_DETAIL"
        models = QueueModels(RuntimeError(internal_detail))
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=models),
        )
        client = create_app(service).test_client()

        with self.assertLogs(app_module.logger, level="WARNING") as captured:
            response = client.post(
                "/process_image",
                data={"file": (make_upload(), "sample.png", "image/png")},
                content_type="multipart/form-data",
            )

        body = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 502)
        self.assertNotIn(internal_detail, body)
        self.assertNotIn(internal_detail, " ".join(captured.output))

    def test_unexpected_service_error_is_sanitized(self) -> None:
        internal_detail = "INTERNAL_UNEXPECTED_DETAIL"
        client = create_app(FakeService(RuntimeError(internal_detail))).test_client()

        with self.assertLogs(app_module.logger, level="ERROR") as captured:
            response = client.post(
                "/process_image",
                data={"file": (make_upload(), "sample.png", "image/png")},
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 500)
        self.assertNotIn(internal_detail, response.get_data(as_text=True))
        self.assertNotIn(internal_detail, " ".join(captured.output))

    def test_gemini_service_rejects_invalid_json_response(self) -> None:
        models = QueueModels(SimpleNamespace(text="not-json"))
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=models),
        )

        with self.assertRaisesRegex(FashionServiceError, "JSON"):
            service.process(make_png_bytes(), generate_images=False)

    def test_gemini_service_rejects_invalid_response_shape(self) -> None:
        models = QueueModels(SimpleNamespace(text="[]"))
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=models),
        )

        with self.assertRaisesRegex(FashionServiceError, "不正な形式"):
            service.process(make_png_bytes(), generate_images=False)

    def test_gemini_service_rejects_invalid_generated_image(self) -> None:
        models = QueueModels(analysis_response(), image_response(b"not an image"))
        service = GeminiFashionService(
            "test-key",
            client=SimpleNamespace(models=models),
        )

        result = service.process(make_png_bytes(), generate_images=True)

        self.assertEqual(result["generated_images"], {})
        self.assertIn("upper_body_clothing", result["generation_errors"])
        self.assertNotIn("not an image", result["generation_errors"]["upper_body_clothing"])


if __name__ == "__main__":
    unittest.main()

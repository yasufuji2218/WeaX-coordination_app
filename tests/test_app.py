import unittest
from io import BytesIO

from PIL import Image

from app import create_app


class FakeService:
    def process(self, image_bytes: bytes, generate_images: bool = True) -> dict:
        if not image_bytes:
            raise AssertionError("画像データが渡されていません。")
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


def make_png() -> BytesIO:
    buffer = BytesIO()
    Image.new("RGB", (10, 10), "white").save(buffer, "PNG")
    buffer.seek(0)
    return buffer


class AppTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.client = create_app(FakeService()).test_client()

    def test_index_is_available(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Coordinate Insight", response.get_data(as_text=True))

    def test_process_image_requires_file(self) -> None:
        response = self.client.post("/process_image")
        self.assertEqual(response.status_code, 400)

    def test_process_image_returns_analysis(self) -> None:
        response = self.client.post(
            "/process_image",
            data={"file": (make_png(), "sample.png"), "generate_images": "false"},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["extracted_details"]["footwear"], "白いスニーカー")


if __name__ == "__main__":
    unittest.main()

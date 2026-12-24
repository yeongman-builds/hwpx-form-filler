"""Fictional truncated JSON example / 중간에 잘린 가상 JSON 예시.

Run / 실행: python -m unittest discover -s tests -v
"""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


class InvalidJsonTest(unittest.TestCase):
    def test_truncated_json_preserves_source_and_existing_output(self):
        """Reject truncated JSON before writing / 잘린 JSON은 쓰기 전에 거부."""
        script = Path(__file__).resolve().parents[1] / "hwpx_fill.py"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            form = root / "fictional.hwpx"
            output = root / "output.hwpx"
            spec = root / "spec.json"
            with zipfile.ZipFile(form, "w") as archive:
                archive.writestr("mimetype", "application/hwp+zip")
                archive.writestr("Contents/section0.xml", "<section/>")
            original = form.read_bytes()
            previous = "Fictional output / 가상 출력".encode("utf-8")
            output.write_bytes(previous)
            spec.write_text('{"fills": [', encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(script), "fill", str(form), str(output), str(spec)],
                capture_output=True, text=True, timeout=10,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("JSONDecodeError", result.stderr)
            self.assertNotIn("ok ->", result.stdout)
            self.assertEqual(form.read_bytes(), original)
            self.assertEqual(output.read_bytes(), previous)


if __name__ == "__main__":
    unittest.main()

"""Fictional incomplete input example / 필수 값이 빠진 가상 입력 예시.

Run / 실행: python -m unittest discover -s tests -v
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from hwpx_fill import make_para


class MissingLinesTest(unittest.TestCase):
    def test_missing_lines_preserves_source_and_output(self):
        """Reject missing lines before writing / lines 누락 시 파일 쓰기 전에 실패."""
        script = Path(__file__).resolve().parents[1] / "hwpx_fill.py"
        label = "Example field / 예시 항목"
        # Minimal fictional XML archive / 최소 구성의 가상 XML 압축 파일.
        xml = "".join(
            '<hp:tc id="{}"><hp:subList>{}</hp:subList></hp:tc>'.format(
                index, make_para(text, "0", "0")
            )
            for index, text in enumerate([label, ""])
        )
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            form = root / "fictional.hwpx"
            output = root / "output.hwpx"
            spec = root / "spec.json"
            with zipfile.ZipFile(form, "w") as archive:
                archive.writestr("mimetype", "application/hwp+zip")
                archive.writestr("Contents/section0.xml", xml)
            original = form.read_bytes()
            spec.write_text(json.dumps({"fills": [
                {"label": label, "lines": ["Example value / 예시 값"]},
                {"label": label},
            ]}), encoding="utf-8")

            for existing_output in (False, True):
                with self.subTest(existing_output=existing_output):
                    if existing_output:
                        output.write_bytes(original)
                    result = subprocess.run(
                        [sys.executable, str(script), "fill", str(form),
                         str(output), str(spec)],
                        capture_output=True, text=True, timeout=10,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("KeyError: 'lines'", result.stderr)
                    self.assertNotIn("ok ->", result.stdout)
                    self.assertEqual(form.read_bytes(), original)
                    if existing_output:
                        self.assertEqual(output.read_bytes(), original)
                    else:
                        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()

"""Fictional form with a missing replacement target / 교체할 문구가 없는 가상 신청서 예시."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


class MissingReplacementTest(unittest.TestCase):
    def test_missing_second_target_preserves_existing_output(self):
        """Avoid partial replacements / 일부 문구만 교체된 결과를 저장하지 않음."""
        script = Path(__file__).resolve().parents[1] / "hwpx_fill.py"
        missing = "Example B / 예시 B"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            form = root / "fictional.hwpx"
            output = root / "output.hwpx"
            spec = root / "spec.json"
            with zipfile.ZipFile(form, "w") as archive:
                archive.writestr("mimetype", "application/hwp+zip")
                archive.writestr("Contents/section0.xml", "<section>□ Example A / 예시 A</section>")
            original = form.read_bytes()
            previous = "Previous example / 이전 예시".encode("utf-8")
            output.write_bytes(previous)
            spec.write_text(json.dumps({"replace": [
                ["□", "■"],
                [missing, "Example C / 예시 C"],
            ]}), encoding="utf-8")

            result = subprocess.run(
                [sys.executable, "-X", "utf8", str(script), "fill",
                 str(form), str(output), str(spec)],
                capture_output=True, text=True, encoding="utf-8", timeout=10,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn(f"replace text not found: {missing!r}", result.stderr)
            self.assertNotIn("ok ->", result.stdout)
            self.assertEqual(form.read_bytes(), original)
            self.assertEqual(output.read_bytes(), previous)


if __name__ == "__main__":
    unittest.main()

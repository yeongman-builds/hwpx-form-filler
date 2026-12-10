"""Fictional repeated-label example / 동명 필드의 가상 예시.

Run / 실행: python -m unittest discover -s tests -v
"""
import json
from pathlib import Path
import unittest

from hwpx_fill import cell_text, cells, fill_cell, make_para


class ExampleDatesTest(unittest.TestCase):
    def test_second_date_preserves_first_value(self):
        """Target only the second matching label / 두 번째 동명 필드만 변경."""
        spec_path = Path(__file__).resolve().parents[1] / "examples/spec.example.json"
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        date_fills = [fill for fill in spec["fills"] if fill["label"] == "생년월일"]
        self.assertEqual(len(date_fills), 2)

        # Minimal fictional XML cells / 최소 구성의 가상 XML 칸.
        xml = "".join(
            '<hp:tc id="{}"><hp:subList>{}</hp:subList></hp:tc>'.format(
                index, make_para(text, "0", "0")
            )
            for index, text in enumerate(["생년월일", "", "생년월일", ""])
        )
        first = fill_cell(xml, **date_fills[0])
        first_spans = cells(first)
        a, b = first_spans[1]
        first_value = first[a:b]
        self.assertEqual(cell_text(first_value), "2099.01.01")
        a, b = first_spans[3]
        self.assertEqual(cell_text(first[a:b]), "")

        result = fill_cell(first, **date_fills[1])
        result_cells = [result[a:b] for a, b in cells(result)]
        self.assertEqual(len(result_cells), 4)
        self.assertEqual(result_cells[1], first_value)
        self.assertEqual(
            [cell_text(cell) for cell in result_cells],
            ["생년월일", "2099.01.01", "생년월일", "2099.02.01"],
        )


if __name__ == "__main__":
    unittest.main()

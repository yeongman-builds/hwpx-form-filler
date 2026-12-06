#!/usr/bin/env python3
"""hwpx-form-filler: fill table cells in a Hangul (.hwpx) form from a JSON spec.

Usage:
  python hwpx_fill.py dump  form.hwpx                 # list table cells with their index and text
  python hwpx_fill.py fill  form.hwpx out.hwpx spec.json

No third-party packages. Python 3.8+.
"""
import html
import json
import os
import re
import sys
import tempfile
import zipfile

SECTION_RE = re.compile(r"Contents/section\d+\.xml$")
CELL_RE = re.compile(r"<hp:tc .*?</hp:tc>", re.S)
TEXT_RE = re.compile(r"<hp:t>(.*?)</hp:t>", re.S)
SUBLIST_RE = re.compile(r"(<hp:subList[^>]*>)(.*?)(</hp:subList>)", re.S)
FIRST_PARA_RE = re.compile(r'<hp:p [^>]*paraPrIDRef="(\d+)".*?charPrIDRef="(\d+)"', re.S)


def cell_text(xml):
    return html.unescape("".join(TEXT_RE.findall(xml))).strip()


def cells(xml):
    return [(m.start(), m.end()) for m in CELL_RE.finditer(xml)]


def make_para(text, para_style, char_style):
    t = html.escape(text, quote=False)
    return (
        f'<hp:p id="2147483648" paraPrIDRef="{para_style}" styleIDRef="0" '
        f'pageBreak="0" columnBreak="0" merged="0">'
        f'<hp:run charPrIDRef="{char_style}"><hp:t>{t}</hp:t></hp:run></hp:p>'
    )


def fill_cell(xml, label, lines, offset=1, nth=0, para_style=None, char_style=None):
    """Find the nth cell whose text starts with `label`, then write `lines`
    into the cell `offset` positions after it (offset 0 = the same cell)."""
    spans = cells(xml)
    hits = [i for i, (a, b) in enumerate(spans) if cell_text(xml[a:b]).startswith(label)]
    if len(hits) <= nth:
        raise SystemExit(f"label not found: {label!r} (nth={nth})")
    a, b = spans[hits[nth] + offset]
    cell = xml[a:b]
    m = SUBLIST_RE.search(cell)
    if not m:
        raise SystemExit(f"no text area in target cell for {label!r}")
    first = FIRST_PARA_RE.search(m.group(2))
    ps = para_style or (first.group(1) if first else "0")
    cs = char_style or (first.group(2) if first else "0")
    body = "".join(make_para(line, ps, cs) for line in lines)
    return xml[:a] + cell[: m.start(2)] + body + cell[m.end(2):] + xml[b:]


def unpack(path, dest):
    with zipfile.ZipFile(path) as z:
        z.extractall(dest)


def repack(src_dir, out_path):
    # mimetype must be the first entry and stored uncompressed.
    with zipfile.ZipFile(out_path, "w") as z:
        z.write(os.path.join(src_dir, "mimetype"), "mimetype", compress_type=zipfile.ZIP_STORED)
        for root, _, files in os.walk(src_dir):
            for fn in files:
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, src_dir).replace(os.sep, "/")
                if rel != "mimetype":
                    z.write(p, rel, compress_type=zipfile.ZIP_DEFLATED)


def section_files(root):
    out = []
    for r, _, files in os.walk(root):
        for fn in files:
            rel = os.path.relpath(os.path.join(r, fn), root).replace(os.sep, "/")
            if SECTION_RE.search(rel):
                out.append(os.path.join(r, fn))
    return sorted(out)


def cmd_dump(form):
    with tempfile.TemporaryDirectory() as tmp:
        unpack(form, tmp)
        for sec in section_files(tmp):
            xml = open(sec, encoding="utf-8").read()
            print(f"== {os.path.basename(sec)}")
            for i, (a, b) in enumerate(cells(xml)):
                text = cell_text(xml[a:b]).replace("\n", " ")
                print(f"[{i:3}] {text[:60] or '(empty)'}")


def cmd_fill(form, out, spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        unpack(form, tmp)
        sec = section_files(tmp)[spec.get("section", 0)]
        xml = open(sec, encoding="utf-8").read()
        for f in spec.get("fills", []):
            xml = fill_cell(
                xml, f["label"], f["lines"], f.get("offset", 1), f.get("nth", 0),
                f.get("para_style"), f.get("char_style"),
            )
        for old, new, *count in spec.get("replace", []):
            old_x, new_x = html.escape(old, quote=False), html.escape(new, quote=False)
            if old_x not in xml:
                raise SystemExit(f"replace text not found: {old!r}")
            xml = xml.replace(old_x, new_x, *(count or [1]))
        open(sec, "w", encoding="utf-8").write(xml)
        if os.path.exists(out):
            os.remove(out)
        repack(tmp, out)
    print(f"ok -> {out}")


def main(argv):
    if len(argv) >= 3 and argv[1] == "dump":
        cmd_dump(argv[2])
    elif len(argv) >= 5 and argv[1] == "fill":
        cmd_fill(argv[2], argv[3], argv[4])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

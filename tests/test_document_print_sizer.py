#!/usr/bin/env python3
"""Tests for Document Print Sizer.

Runnable two ways:
    python tests/test_document_print_sizer.py   # plain, no pytest needed
    pytest tests/                               # if pytest is installed

Uses only the synthetic fictional images in examples/.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "document_print_sizer.py"
FRONT = ROOT / "examples" / "sample-id-front.jpg"
BACK = ROOT / "examples" / "sample-id-back.jpg"
PAGE = ROOT / "examples" / "sample-page.jpg"

A4_PT = (595.2, 841.92)  # A4 at 72 pt/inch, as written by Pillow


def run_cli(*args):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def pdf_pages(pdf_path):
    """Return list of (width_pt, height_pt) per page from MediaBox."""
    data = Path(pdf_path).read_bytes()
    boxes = re.findall(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\]", data)
    assert boxes, "no MediaBox found - not a valid PDF?"
    return [(float(x2) - float(x1), float(y2) - float(y1))
            for x1, y1, x2, y2 in boxes]


def assert_a4(pdf_path, expected_pages):
    pages = pdf_pages(pdf_path)
    assert len(pages) == expected_pages, f"{len(pages)} pages, want {expected_pages}"
    for w, h in pages:
        assert abs(w - A4_PT[0]) < 2 and abs(h - A4_PT[1]) < 2, (w, h)


def test_cli_help():
    out = subprocess.run([sys.executable, str(SCRIPT), "--help"],
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0
    for flag in ("--preset", "--width-mm", "--corners", "--preview",
                 "--auto-whiten", "--tight"):
        assert flag in out.stdout, flag


def test_id_card_preset():
    with tempfile.TemporaryDirectory() as tmp:
        pdf, preview = Path(tmp) / "id.pdf", Path(tmp) / "preview.jpg"
        out = run_cli(pdf, FRONT, BACK, "--preset", "id-card",
                      "--preview", preview)
        assert "1 page(s), A4" in out
        assert "83.0x53.4mm" in out  # 80mm card + 1.5mm surround each side
        assert pdf.stat().st_size > 10_000
        assert preview.exists() and preview.stat().st_size > 5_000
        assert_a4(pdf, 1)


def test_page_document_auto_whiten():
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "page.pdf"
        out = run_cli(pdf, PAGE, "--width-mm", "195",
                      "--auto-whiten", "--tight")
        assert "whiten=True" in out
        assert "edge outside%" in out
        assert "195.0x" in out
        assert_a4(pdf, 1)


def test_manual_corners():
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "manual.pdf"
        out = run_cli(pdf, FRONT, BACK, "--preset", "id-card",
                      "--corners", "172,180;1028,135;1058,675;202,720",
                      "--corners", "160,271;1049,303;1033,748;145,716")
        assert out.count("corners=manual") == 2
        assert_a4(pdf, 1)


def test_multiple_pairs_pagination():
    with tempfile.TemporaryDirectory() as tmp:
        pdf, preview = Path(tmp) / "pairs.pdf", Path(tmp) / "pairs.jpg"
        out = run_cli(pdf, FRONT, BACK, FRONT, BACK, FRONT, BACK,
                      "--preset", "id-card", "--preview", preview)
        assert "2 page(s), A4" in out  # 2 pairs page 1, 1 pair page 2
        assert preview.exists()
        assert (Path(tmp) / "pairs_p2.jpg").exists()
        assert_a4(pdf, 2)


TESTS = [test_cli_help, test_id_card_preset, test_page_document_auto_whiten,
         test_manual_corners, test_multiple_pairs_pagination]

if __name__ == "__main__":
    failed = 0
    for test in TESTS:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as exc:  # noqa: BLE001 - report and continue
            failed += 1
            print(f"FAIL {test.__name__}: {exc}")
    print(f"{len(TESTS) - failed}/{len(TESTS)} tests passed")
    sys.exit(1 if failed else 0)

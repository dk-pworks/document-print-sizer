# Changelog

All notable changes to Document Print Sizer are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project uses [Semantic Versioning](https://semver.org/).

## [1.1.0] - 2026-12-17

### Added

- `examples/` with synthetic, fictional sample images (ID card front,
  ID card back, page document), the `make_examples.py` generator that
  created them, and worked example commands with expected output.
- `tests/` — a test suite runnable with plain Python or pytest,
  covering CLI help, the ID-card preset, page documents with
  auto-whiten, manual corners, and multi-pair pagination.
- This changelog.

### Changed

- README polish: examples and testing sections, privacy note,
  print-at-100% warning kept prominent, version note, and the options
  table completed (`--target-aspect`, `nid` preset alias).

## [1.0.0] - 2026-12-16

### Added

- Initial release by DK PWORKS.
- Agent skill (`SKILL.md`) and Python CLI
  (`scripts/document_print_sizer.py`) that turn photos of ID cards
  and documents into print-ready A4 PDFs at 300 dpi.
- Automatic corner detection with manual `--corners` override,
  corner-by-corner perspective correction, background removal.
- ID-card preset: 80 mm width, 1.5 mm surrounding, 4 mm gap,
  front above back, pairs never split across pages.
- Page-document handling: tight crop, `--auto-whiten` white-paper
  detection, `--tight` edge outside-area report.
- Colour correction for text visibility only — content is never
  redrawn or invented. Fully local processing.
- Per-page preview images for verification before printing.

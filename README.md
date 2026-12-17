# Document Print Sizer

**By DK PWORKS** · Version 1.1.0 · [Changelog](CHANGELOG.md)

**Turn photos of ID cards and documents into print-ready A4 PDFs — correctly sized, straightened, and centred, ready to print at 100%.**

Document Print Sizer is an agent skill and command-line tool for print shops, service centres, and anyone who regularly prints photographed documents. Give it one or more images; it removes the extra background, fixes each document corner by corner (the same idea as Photoshop's Free Transform with Ctrl-dragged corners), corrects colour so text reads clearly, and lays everything out in the middle of an A4 page.

It works as a skill for AI agents (Claude, Antigravity, and other SKILL.md-compatible agents) and as a standalone Python CLI.

## Why

Photographing an ID card or a page and printing it "as is" rarely works: the card comes out the wrong size, tilted, surrounded by table and fingers, and a white page prints grey and wastes ink. This tool encodes the practical rules that fix all of that:

- **ID cards** are sized slightly smaller than the physical card (80 mm wide), with a small 1.5 mm surrounding margin, front on top and back below with a close 4 mm gap.
- **Page documents** are cropped tight to the page edge — no surrounding area at all.
- **White paper stays white.** If a document's background was white, it is made white again with clear, dark text, so printing does not waste ink on a grey background. If the background is coloured, it is left as it is, with only gentle colour correction for visibility.
- **Content is never altered.** Colour correction only — text is never redrawn, rewritten, or invented.
- **Multiple documents are organised automatically.** Card fronts are paired with their backs, pairs are never split across pages, and two pairs fit on one A4 page.

## Features

- Automatic document corner detection with manual corner override
- Perspective correction (corner-by-corner, not a plain crop)
- Background and screenshot-bar removal
- Smart background handling: automatic white-paper detection and whitening
- Edge inspection report for page documents (outside area per side)
- Colour correction for faint or low-contrast text
- A4 layout at 300 dpi, centred in the middle of the page
- Preview image generated for every page, for verification before printing
- Fully local processing — documents never leave the machine

## Installation

```bash
git clone https://github.com/dk-pworks/document-print-sizer.git
cd document-print-sizer
pip install -r requirements.txt
```

Requires Python 3.10+, OpenCV, NumPy, and Pillow.

## Usage

ID card, front and back on one A4 page:

```bash
python scripts/document_print_sizer.py output.pdf front.jpg back.jpg --preset id-card
```

Page document (white-paper handling and edge check enabled):

```bash
python scripts/document_print_sizer.py output.pdf page.jpg \
    --width-mm 195 --auto-whiten --tight --preview preview.jpg
```

Sideways document, with manual corners (`TL;TR;BR;BL` per image):

```bash
python scripts/document_print_sizer.py output.pdf front.jpg back.jpg \
    --preset id-card --rotate ccw \
    --corners "166,424;542,436;548,1018;157,1021" \
    --corners "170,430;540,440;545,1010;160,1015"
```

Print the resulting PDF at **100% / Actual size** (not "Fit to page").

### Options

| Option | Description |
| --- | --- |
| `--preset id-card` | Card sizing: 80 mm wide, standard card aspect ratio, 1.5 mm surrounding, 4 mm gap (`nid` is accepted as an alias) |
| `--width-mm N` | Print width in millimetres for page documents |
| `--target-aspect N` | Known width/height ratio of the document, to undo foreshortening (set automatically by the card preset) |
| `--auto-whiten` | Whiten the background only if it looks like white paper |
| `--whiten` | Always whiten the background |
| `--tight` | Report outside area on each edge of a page document |
| `--corners "TL;TR;BR;BL"` | Manual corners per image (repeat per image) |
| `--rotate ccw\|cw` | Rotate when the document's top is on the side of the photo |
| `--flip180` | Flip if the result is upside down |
| `--gap-mm N` | Gap between stacked items (default 4 mm) |
| `--surround-mm N` | Surrounding margin taken around a card |
| `--preview file.jpg` | Write a preview image for every page |

## Examples

Synthetic, fictional sample images (no real personal data) and worked
commands with expected output live in [`examples/`](examples/README.md):

```bash
python scripts/document_print_sizer.py id-card.pdf \
    examples/sample-id-front.jpg examples/sample-id-back.jpg \
    --preset id-card --preview id-card-preview.jpg
```

## Testing

```bash
python tests/test_document_print_sizer.py   # plain Python, no pytest needed
# or: pytest tests/
```

The tests cover CLI help, the ID-card preset, page documents with
auto-whiten, manual corners, and multi-pair pagination, and verify
that every output page is A4.

## Privacy

All processing is **fully local**. Images are read from disk, corrected
in memory, and written as a PDF on the same machine. Nothing is
uploaded anywhere, and there are no accounts, API keys, or network
calls. Identity documents should never be sent to a cloud service
just to resize them.

> ⚠️ Print the PDF at **100% / Actual size**. "Fit to page" or any
> scaling option will change the card/document size on paper.

## Use as an agent skill

This repository is a self-contained skill. Point your agent at it, or copy the folder into your agent's skills directory. The agent reads [`SKILL.md`](SKILL.md), which contains the complete workflow: how to identify each document, choose card or page handling, organise multiple images, verify every preview, and deliver a print-ready PDF.

Compatible with Claude, Antigravity, and other agents that support the `SKILL.md` convention.

## Design principles

1. **Print-first.** Every default — size, gap, margin, background handling — is chosen for how the result looks on paper, not on screen.
2. **Never invent content.** Sizing and colour correction only. What was in the photo is what prints.
3. **Verify before delivery.** A preview of every page is checked for corners, orientation, ordering, and outside area before the PDF is handed over.
4. **Private by default.** All processing is local. Identity documents should never be uploaded to a cloud service for resizing.

## License

MIT — see [LICENSE](LICENSE).

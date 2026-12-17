---
name: document-print-sizer
version: 1.1.0
author: DK PWORKS
description: Turn photos of ID cards and documents into print-ready A4 PDFs. Use whenever a user provides image(s) of an ID card, meter/utility card, certificate, form, practice sheet, prescription, or any document and wants it sized for printing. Handles corner-by-corner perspective correction, background removal, card sizing with a small surrounding margin, tight page-document cropping, white-paper whitening, colour correction for text visibility, and automatic organisation of multiple documents.
---

# Document Print Sizer

Convert document and card photos into print-ready PDFs. Paper is **always
A4**, and images sit **centred in the middle of the page** (horizontally and
vertically as a group), at 300 dpi. Tell the user to print at
**100% / Actual size**, not "Fit to page".

## Workflow

1. **Look at each image first.** What document is it, which way is up, is it
   a card or a page document, and does its background look like white paper?
2. **Organise multiple images yourself.** Match each card front with its
   back (front on top, back below — reorder if the back was sent first).
   Keep pairs in order, never split a pair across pages, fit two pairs per
   A4 page with a larger break between pairs, and put further pairs on the
   following pages. Other documents each get their own page, in order.
3. **Run the script** (see Usage), then **view the preview of every page**
   and check corners, orientation, ordering, text visibility, and that no
   outside area remains. If a corner is wrong, re-run with manual
   `--corners`. Deliver the PDF only after this check.

## Sizing rules

### Cards (ID card, meter card, any card)

- Size slightly smaller than the physical card, not too small:
  **80 mm wide** (`--preset id-card`).
- Take a **small surrounding margin (1.5 mm)** around the card; do not crop
  tight to the card edge.
- Front on top, back below, with a close **4 mm gap**.

### Page documents (certificate, form, sheet, letter)

- Take **no background or surrounding area at all** — corners tight to the
  page edge, just the document, nothing outside it on any side. Use
  `--tight` to get an outside-area report per edge and tighten manual
  corners until the preview is clean.
- Print width around **195 mm** unless the user asks otherwise.

### Colour correction

- Colour only. **Never change, rewrite, redraw, or invent text or content.**
- If the document's background **looks like it was white**, make the
  background white and the text clear and dark (`--auto-whiten` decides
  this from the image), so the print is not grey and does not waste ink.
- If the background is **not white** (coloured paper, card, coloured
  certificate, photo), do not whiten. Apply only gentle colour correction
  for good visibility and keep the real colour.

### Method

Not a plain crop. Fix each document corner by corner — the equivalent of
Photoshop Free Transform (Ctrl+T) with Ctrl-dragged corners — so a tilted
or imperfectly photographed document becomes a clean rectangle. Remove
extra background, table, fingers at the edges, and screenshot bars.
Automatic corner detection handles many photos; pale documents on pale
surfaces, plastic sleeves, and full-page documents often need manual
corners. Estimate them from the image (a coordinate grid overlay helps)
and verify with the preview.

## Usage

```bash
python scripts/document_print_sizer.py output.pdf front.jpg back.jpg \
    --preset id-card --preview preview.jpg

python scripts/document_print_sizer.py output.pdf page.jpg \
    --width-mm 195 --auto-whiten --tight --preview preview.jpg
```

- `--preset id-card`: 80 mm card width, standard card aspect ratio,
  1.5 mm surrounding, 4 mm gap.
- `--corners "TL;TR;BR;BL"`: manual corners, repeated once per image.
- `--rotate ccw|cw`: the document's top is on the side of the photo.
  Determine the direction from the text orientation; do not assume.
- `--flip180`: the result came out upside down.
- `--preview file.jpg`: writes a preview for every page
  (`file.jpg`, `file_p2.jpg`, ...). Always inspect them.
- Mixed batches (cards plus page documents): run the script once per group
  and merge the PDFs (for example with `pdfunite`), keeping the user's
  document order.

## Requirements and privacy

Python 3.10+ with OpenCV (`opencv-python-headless`), NumPy, and Pillow —
see `requirements.txt`. Process documents locally only; never upload
identity documents to cloud tools for sizing.

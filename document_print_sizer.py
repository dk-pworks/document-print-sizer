#!/usr/bin/env python3
"""Document Print Sizer.

Turn photos of ID cards and documents into print-ready A4 PDFs:
corner-by-corner perspective correction, background removal, colour
correction for text visibility (content is never redrawn or changed),
and layout centred in the middle of the page at 300 dpi.

Examples:
  document_print_sizer.py out.pdf front.jpg back.jpg --preset id-card
  document_print_sizer.py out.pdf page.jpg --width-mm 195 --auto-whiten --tight
  document_print_sizer.py out.pdf a.jpg b.jpg --preset id-card --rotate ccw \
      --corners "166,424;542,436;548,1018;157,1021" --corners "..."
Corners are image TL;TR;BR;BL. Always inspect the preview afterwards and
re-run with manual corners / --flip180 if a corner or orientation is wrong.
"""
import argparse, sys
import cv2
import numpy as np
from PIL import Image

A4_W, A4_H, DPI = 2480, 3508, 300  # A4 at 300 dpi

def order(pts):
    pts = np.array(pts, dtype=np.float32).reshape(4, 2)
    s, d = pts.sum(1), pts[:, 0] - pts[:, 1]
    return np.array([pts[np.argmin(s)], pts[np.argmax(d)],
                     pts[np.argmax(s)], pts[np.argmin(d)]], dtype=np.float32)

def quad_from_hull(contour):
    hull = cv2.convexHull(contour)
    for eps in (0.02, 0.03, 0.015, 0.05, 0.01):
        approx = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(approx) == 4:
            return order(approx.reshape(4, 2))
    return None

def candidates(im):
    out = []
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    edges = cv2.dilate(cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 150),
                       np.ones((3, 3), np.uint8), iterations=1)
    cnts, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cnts:
        q = quad_from_hull(max(cnts, key=cv2.contourArea))
        if q is not None: out.append(("edge", q))
    # bright, low-saturation paper/card mask (works on coloured cloth/table)
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(int)
    mx, mn = rgb.max(2), rgb.min(2)
    for bright, rb in ((140, 25), (130, 20), (150, 30)):
        mask = ((mx > bright) & ((rgb[:, :, 0] - rgb[:, :, 2]) < rb)
                & ((mx - mn) < 65)).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
        n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
        if n > 1:
            k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
            comp = (lab == k).astype(np.uint8)
            cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if cnts:
                q = quad_from_hull(max(cnts, key=cv2.contourArea))
                if q is not None: out.append((f"paper{bright}", q))
    return out

def score(q, shape, target_aspect):
    h, w = shape[:2]
    if (q[:, 0] < -5).any() or (q[:, 0] > w + 5).any() or \
       (q[:, 1] < -5).any() or (q[:, 1] > h + 5).any():
        return -1e9
    area = cv2.contourArea(q)
    frac = area / (w * h)
    if not 0.05 < frac < 0.92:
        return -1e9
    top = np.linalg.norm(q[1] - q[0]); side = np.linalg.norm(q[3] - q[0])
    aspect = max(top, side) / max(min(top, side), 1)
    s = -abs(np.log(aspect / target_aspect)) * 3 if target_aspect else 0
    s -= abs(frac - 0.35)  # document usually fills a good part of the photo
    return s

def detect(im, target_aspect):
    cands = candidates(im)
    if not cands:
        raise SystemExit("no document corners found; pass --corners manually")
    name, q = max(cands, key=lambda c: score(c[1], im.shape, target_aspect))
    return name, q

def colour_correct(im, whiten=False):
    """White-balance + gentle local contrast so faint text reads better.
    Colour/contrast only: nothing is redrawn, rewritten or invented.
    whiten=True (page-type document whose paper was white): flatten
    lighting/shadow by dividing by a blurred background estimate, push
    paper to pure white, keep text dark/clear; print uses far less ink
    than a grey/dark background. No CLAHE here: it re-greys the paper."""
    if whiten:
        small = cv2.resize(im, (max(1, im.shape[1]//8), max(1, im.shape[0]//8)))
        small = cv2.medianBlur(small, 5)
        bg = cv2.GaussianBlur(cv2.resize(small, (im.shape[1], im.shape[0])), (0, 0), 8)
        norm = cv2.divide(im, bg, scale=255)
        norm = np.clip((norm.astype(np.float32) - 85) * (255.0 / 150.0), 0, 255)
        im = norm.astype(np.uint8)
        blur = cv2.GaussianBlur(im, (0, 0), 2)
        return cv2.addWeighted(im, 1.5, blur, -0.5, 0)
    arr = im.astype(np.float32)
    for c in range(3):  # per-channel white/black point stretch
        lo, hi = np.percentile(arr[:, :, c], [0.5, 99.5])
        arr[:, :, c] = np.clip((arr[:, :, c] - lo) * 255.0 / max(hi - lo, 1), 0, 255)
    im = arr.astype(np.uint8)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(l)
    im = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)
    blur = cv2.GaussianBlur(im, (0, 0), 2)
    return cv2.addWeighted(im, 1.35, blur, -0.35, 0)  # mild unsharp


def looks_white(im):
    """True if the document background looks like it was white paper:
    bright and low saturation over most of the page. Coloured paper/card/
    certificate/photo -> False (simple colour correction only, no whiten)."""
    hsv = cv2.cvtColor(cv2.resize(im, (200, 200)), cv2.COLOR_BGR2HSV)
    sat, val = hsv[:, :, 1], hsv[:, :, 2]
    return float(np.median(sat)) < 38 and float(np.median(val)) > 105 and \
        float((val > 150).mean()) > 0.45 and float((sat > 80).mean()) < 0.08

def tight_inset(im):
    """Page-type document edge check (report only, never auto-crop: tested
    2026-12-16, auto-shaving cut real text). Reports strongly-coloured
    (outside cloth/finger/table) share in each outer band so manual
    corners can be tightened and the preview re-checked side by side."""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    sat, val = hsv[:, :, 1], hsv[:, :, 2]
    h, w = im.shape[:2]; bh, bw = max(2, h // 60), max(2, w // 60)
    def share(s, v): return round(float(((s > 90) & (v < 210)).mean()) * 100, 1)
    print(f"  edge outside% top{share(sat[:bh], val[:bh])} "
          f"bottom{share(sat[-bh:], val[-bh:])} "
          f"left{share(sat[:, :bw], val[:, :bw])} "
          f"right{share(sat[:, -bw:], val[:, -bw:])}")
    return im

def expand_quad(q, args):
    """Take a little of the surrounding around a card (user rule): expand
    the corner quad outward by surround-mm on every side, in photo space."""
    s=args.surround_mm
    if not s: return q
    card_h=args.width_mm/args.target_aspect if args.target_aspect else args.width_mm
    dim_top=card_h if args.rotate in ("ccw","cw") else args.width_mm
    dim_side=args.width_mm if args.rotate in ("ccw","cw") else card_h
    top=q[1]-q[0]; side=q[3]-q[0]
    ux=top/max(np.linalg.norm(top),1); uy=side/max(np.linalg.norm(side),1)
    mx=np.linalg.norm(top)*s/dim_top; my=np.linalg.norm(side)*s/dim_side
    return np.array([q[0]-ux*mx-uy*my, q[1]+ux*mx-uy*my,
                     q[2]+ux*mx+uy*my, q[3]-ux*mx+uy*my],dtype=np.float32)

def process(path, args, manual):
    im = cv2.imread(path)
    if im is None:
        raise SystemExit(f"cannot read {path}")
    if manual:
        q = order([tuple(map(float, p.split(","))) for p in manual.split(";")])
        how = "manual"
    else:
        how, q = detect(im, args.target_aspect)
    q = expand_quad(q, args)
    top = np.linalg.norm(q[1] - q[0]); side = np.linalg.norm(q[3] - q[0])
    total_w_mm = args.width_mm + 2*(args.surround_mm or 0)
    out_w = int(round(total_w_mm / 25.4 * DPI))
    if args.target_aspect:  # known card/document ratio: undo foreshortening
        landscape = args.rotate in ("ccw", "cw") or top >= side
        total_h_mm = args.width_mm/args.target_aspect + 2*(args.surround_mm or 0)
        h_out = int(round(total_h_mm / 25.4 * DPI))
        w_px, h_px = (out_w, h_out) if landscape else (h_out, out_w)
        # warp in photo orientation first, rotate after
        ww, hh = (h_px, w_px) if args.rotate in ("ccw", "cw") else (w_px, h_px)
    else:
        scale = out_w / side if args.rotate in ("ccw", "cw") else out_w / top
        ww, hh = int(round(top * scale)), int(round(side * scale))
        w_px, h_px = (hh, ww) if args.rotate in ("ccw", "cw") else (ww, hh)
    dst = np.array([[0, 0], [ww - 1, 0], [ww - 1, hh - 1], [0, hh - 1]], np.float32)
    warped = cv2.warpPerspective(im, cv2.getPerspectiveTransform(q, dst), (ww, hh),
                                 flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if args.rotate == "ccw":
        warped = cv2.rotate(warped, cv2.ROTATE_90_COUNTERCLOCKWISE)
    elif args.rotate == "cw":
        warped = cv2.rotate(warped, cv2.ROTATE_90_CLOCKWISE)
    if args.flip180:
        warped = cv2.rotate(warped, cv2.ROTATE_180)
    if args.tight: warped = tight_inset(warped)
    whiten = args.whiten or (args.auto_whiten and looks_white(warped))
    print(f"  whiten={whiten} tight={args.tight}")
    warped = colour_correct(warped, whiten)
    print(f"{path}: corners={how} {q.astype(int).tolist()} -> {w_px}x{h_px}px "
          f"({w_px/DPI*25.4:.1f}x{h_px/DPI*25.4:.1f}mm)")
    return Image.fromarray(cv2.cvtColor(warped, cv2.COLOR_BGR2RGB))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("output"); ap.add_argument("images", nargs="+")
    ap.add_argument("--preset", choices=["id-card", "nid"])
    ap.add_argument("--width-mm", type=float)
    ap.add_argument("--target-aspect", type=float)
    ap.add_argument("--gap-mm", type=float, default=4)
    ap.add_argument("--surround-mm", type=float, default=None,
                    help="little surrounding taken around a card, each side")
    ap.add_argument("--rotate", choices=["none", "ccw", "cw"], default="none")
    ap.add_argument("--flip180", action="store_true")
    ap.add_argument("--whiten", action="store_true", help="page document: paper to pure white, text clear")
    ap.add_argument("--auto-whiten", action="store_true",
                    help="whiten only if background looks white, else simple correction")
    ap.add_argument("--tight", action="store_true",
                    help="page document: report outside share per edge (no auto-crop)")
    ap.add_argument("--corners", action="append", default=[],
                    help="per-image TL;TR;BR;BL, repeat per image")
    ap.add_argument("--preview")
    args = ap.parse_args()
    if args.preset in ("id-card", "nid"):  # slightly smaller than actual 85.6mm card
        args.width_mm = args.width_mm or 80.0
        args.target_aspect = args.target_aspect or 85.6 / 53.98
        if args.surround_mm is None: args.surround_mm = 1.5  # small surrounding margin
    if args.surround_mm is None: args.surround_mm = 0.0
    args.width_mm = args.width_mm or 170.0
    imgs = [process(p, args, args.corners[i] if i < len(args.corners) else None)
            for i, p in enumerate(args.images)]
    gap = int(round(args.gap_mm / 25.4 * DPI))
    pages, group = [], []
    def flush(group):
        total = sum(i.height for i in group) + gap * (len(group) - 1)
        page = Image.new("RGB", (A4_W, A4_H), "white")
        y = (A4_H - total) // 2  # middle of the page
        for img in group:
            page.paste(img, ((A4_W - img.width) // 2, y)); y += img.height + gap
        pages.append(page)
    # Organise: cards stay in front+back pairs, a pair never splits across
    # pages; fit as many whole pairs per A4 page as height allows (2 pairs
    # at card size), group centred in the middle of the page.
    units = [imgs[i:i+2] for i in range(0, len(imgs), 2)] if args.preset in ("id-card", "nid") \
        else [[img] for img in imgs]
    used = 0
    for unit in units:
        uh = sum(i.height for i in unit) + gap * (len(unit) - 1)
        add = uh + (gap * 3 if group else 0)  # bigger break between pairs
        if group and used + add > A4_H - 200:
            flush(group); group, used = [], 0; add = uh
        if group:
            group.append(Image.new("RGB", (1, gap * 2), "white"))
        group.extend(unit); used += add
    if group: flush(group)
    pages[0].save(args.output, "PDF", resolution=float(DPI),
                  save_all=True, append_images=pages[1:])
    if args.preview:  # preview every page, not just the first
        stem = args.preview.rsplit(".", 1)[0]
        for i, pg in enumerate(pages):
            name = args.preview if i == 0 else f"{stem}_p{i+1}.jpg"
            pg.resize((620, 877), Image.LANCZOS).save(name, quality=92)
    print(f"{args.output}: {len(pages)} page(s), A4, centred middle")

if __name__ == "__main__":
    main()

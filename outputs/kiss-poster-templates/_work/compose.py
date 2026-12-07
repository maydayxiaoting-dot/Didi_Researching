"""Compose the wedding version of the It Started with a Kiss poster on the clean plate (2x canvas)."""
import cv2
import numpy as np
from PIL import Image, ImageEnhance

BASE = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates"
WK = f"{BASE}/_work"
CW, CH = 1360, 2000
FENCE_TOP = 1124          # 2x canvas
OUT = f"{WK}/poster_v5.png"


def load_rgba(p, rgb_from=None):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255.0
    if rgb_from:
        a[..., :3] = np.asarray(Image.open(rgb_from).convert("RGB")).astype(np.float32) / 255.0
    return a


def clean_alpha(a, keep_ratio=0.02, close=0):
    m = (a > 0.5).astype(np.uint8)
    if close:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        keep = np.zeros(n, bool)
        keep[1:] = st[1:, cv2.CC_STAT_AREA] >= big * keep_ratio
        m = keep[lab].astype(np.uint8)
    # fill enclosed holes
    inv = (1 - m).astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inv, 4)
    border = set(np.unique(np.concatenate([lab2[0], lab2[-1], lab2[:, 0], lab2[:, -1]])))
    holes = np.isin(lab2, [i for i in range(1, n2) if i not in border])
    solid = np.maximum(m, holes.astype(np.uint8)).astype(np.float32)
    return np.where(solid > 0, np.maximum(a, holes.astype(np.float32)), 0) * solid


def refine_edge(a, erode=1, blur=0.7):
    a = np.clip((a - 0.1) / 0.8, 0, 1).astype(np.float32)
    if erode:
        a = cv2.erode(a, np.ones((2 * erode + 1, 2 * erode + 1), np.uint8))
    return cv2.GaussianBlur(a, (0, 0), blur)


def decontaminate(rgba):
    """Replace semi-transparent edge colours with interior colours (removes background spill)."""
    rgb = (rgba[..., :3] * 255).astype(np.uint8)
    a = rgba[..., 3]
    inner = cv2.erode((a > 0.97).astype(np.uint8), np.ones((9, 9), np.uint8))
    edge = ((a > 0.01) & (inner == 0)).astype(np.uint8)
    fixed = cv2.inpaint(rgb, edge, 5, cv2.INPAINT_TELEA)
    out = rgba.copy()
    out[..., :3] = fixed.astype(np.float32) / 255.0
    return out


def grade(rgba, contrast=1.08, sat=1.12, bright=1.0):
    im = Image.fromarray((rgba[..., :3] * 255).astype(np.uint8))
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(bright)
    out = rgba.copy()
    out[..., :3] = np.asarray(im).astype(np.float32) / 255.0
    return out


def resize(rgba, scale):
    h, w = rgba.shape[:2]
    im = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")
    im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def paste(canvas, layer, x, y, clip_bottom=None):
    """Alpha-over layer onto canvas (float RGB) at top-left (x, y)."""
    h, w = layer.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, CW), min(y + h, CH)
    if x0 >= x1 or y0 >= y1:
        return
    L = layer[y0 - y:y1 - y, x0 - x:x1 - x]
    a = L[..., 3:4].copy()
    if clip_bottom is not None:
        rows = np.arange(y0, y1)[:, None, None]
        a *= np.clip((clip_bottom - rows) / 3.0, 0, 1)
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a) + L[..., :3] * a


def sticker(rgba, border=12, shadow=(10, 12), shadow_blur=9, shadow_op=0.35):
    """White die-cut outline + soft drop shadow, returned as list of (layer, dx, dy)."""
    h, w = rgba.shape[:2]
    pad = border + shadow_blur * 3 + max(shadow) + 4
    a = np.pad(rgba[..., 3], pad)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * border + 1, 2 * border + 1))
    out_m = cv2.dilate((a > 0.4).astype(np.uint8), k).astype(np.float32)
    out_m = cv2.GaussianBlur(out_m, (0, 0), 1.2)
    white = np.dstack([np.ones_like(out_m)] * 3 + [out_m])
    sh = cv2.GaussianBlur(out_m, (0, 0), shadow_blur) * shadow_op
    shadow_l = np.dstack([np.zeros_like(sh)] * 3 + [sh])
    person = np.pad(rgba, ((pad, pad), (pad, pad), (0, 0)))
    return [(shadow_l, -pad + shadow[0], -pad + shadow[1]), (white, -pad, -pad), (person, -pad, -pad)]


def main():
    plate = np.asarray(Image.open(f"{WK}/plate_x4.png").convert("RGB").resize((CW, CH), Image.LANCZOS)).astype(np.float32) / 255.0
    canvas = plate.copy()
    canvas[:FENCE_TOP - 4] = np.maximum(canvas[:FENCE_TOP - 4], 0)  # keep plate as is

    # ---------- top: heads from photo 3 (x4 crop origin p3 (200,290)) ----------
    p3 = load_rgba(f"{WK}/p3_x4_cut.png", f"{WK}/p3_x4.png")
    a3 = clean_alpha(p3[..., 3], keep_ratio=0.01)
    p3[..., 3] = a3
    p3 = grade(decontaminate(p3), contrast=1.06, sat=1.1, bright=1.02)

    def X(x):  # p3 coordinate -> x4 crop coordinate
        return int(round((x - 200) * 4))

    def Y(y):
        return int(round((y - 290) * 4))

    p3[..., 3] = refine_edge(p3[..., 3], erode=2, blur=1.0)
    H4, W4 = p3.shape[:2]
    yy, xx = np.mgrid[0:H4, 0:W4]
    hand = (xx >= X(384)) & (xx < X(485)) & (yy >= Y(545)) & (yy < Y(615)) & ~((xx < X(410)) & (yy >= Y(588)))
    groom_m = (xx >= X(440)) | hand
    bride_m = (xx >= X(207)) & (xx < X(445)) & ~hand

    bride_m = bride_m & ~((xx >= X(420)) & (yy >= Y(540)))
    bride = p3.copy(); bride[..., 3] *= bride_m
    groom = p3.copy(); groom[..., 3] *= (xx >= X(440)) & ~hand
    hl = p3.copy(); hl[..., 3] *= hand

    S = 1.25                                  # x4 crop -> canvas (5x of photo 3)
    def place(layer, px, py, cx, cy):
        L = resize(layer, S)
        paste(canvas, L, int(cx - X(px) * S), int(cy - Y(py) * S), clip_bottom=FENCE_TOP)
    place(groom, 525, 390, 1030, 360)          # groom head centre
    place(bride, 320, 510, 330, 640)           # bride head centre (in front of groom)
    place(hl, 388, 556, 585, 870)              # fingertip next to the bride's cheek

    # ---------- bottom left: holding-hands pair (photo 2) ----------
    p2 = load_rgba(f"{WK}/p2_cut.png", f"{WK}/photos/p2.jpg")
    hs_a = load_rgba(f"{WK}/p2_cut_hs.png")[..., 3]
    cols = np.arange(p2.shape[1])[None, :]
    p2[..., 3] = np.where(cols < 400, hs_a, np.where(cols >= 440, p2[..., 3], np.maximum(hs_a, p2[..., 3])))
    p2[..., 3] = refine_edge(clean_alpha(p2[..., 3], keep_ratio=0.05), erode=0, blur=0.6)
    ys, xs = np.nonzero(p2[..., 3] > 0.05)
    p2 = p2[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    p2 = grade(decontaminate(p2), contrast=1.06, sat=1.08, bright=1.03)
    # make the groom's curtain-cut left edge vertical so it can sit on the poster edge
    a2 = p2[..., 3] > 0.5
    rows = np.arange(int(a2.shape[0] * 0.25), int(a2.shape[0] * 0.97))
    left = np.array([np.argmax(a2[r]) for r in rows], np.float32)
    m = np.polyfit(rows, left, 1)[0]
    im2 = Image.fromarray((p2 * 255).astype(np.uint8), "RGBA").rotate(-np.degrees(np.arctan(m)), expand=True, resample=Image.BICUBIC)
    p2 = np.asarray(im2).astype(np.float32) / 255.0
    ys, xs = np.nonzero(p2[..., 3] > 0.5)
    p2 = p2[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    a2 = p2[..., 3] > 0.5
    rows = np.arange(int(a2.shape[0] * 0.25), int(a2.shape[0] * 0.97))
    edge_x = int(np.percentile([np.argmax(a2[r]) for r in rows], 95))
    print("pair tilt fix", round(float(np.degrees(np.arctan(m))), 2), "deg, edge_x", edge_x)
    s2 = 560 / p2.shape[0]
    p2s = resize(p2, s2)
    bx, by = -int(edge_x * s2) - 3, 1700 - p2s.shape[0]
    for L, dx, dy in sticker(p2s):
        paste(canvas, L, bx + dx, by + dy)

    # ---------- bottom right: bride full length (photo 4) ----------
    p4 = load_rgba(f"{WK}/p4_cut.png", f"{WK}/photos/p4.jpg")
    p4[..., 3] = refine_edge(clean_alpha(p4[..., 3], keep_ratio=0.05), erode=1, blur=0.6)
    ys, xs = np.nonzero(p4[..., 3] > 0.05)
    p4 = p4[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    p4 = grade(decontaminate(p4), contrast=1.05, sat=1.0, bright=1.02)
    s4 = 580 / p4.shape[0]
    p4s = resize(p4, s4)
    rx, ry = 1330 - p4s.shape[1], 1745 - p4s.shape[0]
    for L, dx, dy in sticker(p4s):
        paste(canvas, L, rx + dx, ry + dy)

    out = (canvas.clip(0, 1) * 255).round().astype(np.uint8)
    Image.fromarray(out).save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()

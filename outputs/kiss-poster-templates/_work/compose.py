"""Compose the wedding version of the It Started with a Kiss poster on the clean plate (2x canvas)."""
import cv2
import numpy as np
from PIL import Image, ImageEnhance

BASE = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates"
WK = f"{BASE}/_work"
CW, CH = 1360, 2000
FENCE_TOP = 1124
# p6 heads large above the fence; only skin/sleeve may hang over the top rail.
P6_SCALE = 0.68
P6_ANCHOR_NATIVE = (380, 200)   # between the two faces
P6_ANCHOR_CANVAS = (620, 520)
PAIR_H = 560
OUT = f"{WK}/poster_v18.png"
# same transform as the body — only the clipped-off part is redrawn below the rail
HAND_SCALE = P6_SCALE
HAND_SHIFT_X = 0
HAND_SHIFT_Y = 0
HAND_ROTATE = 0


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
    rgb = (rgba[..., :3] * 255).astype(np.uint8)
    a = rgba[..., 3]
    inner = cv2.erode((a > 0.97).astype(np.uint8), np.ones((9, 9), np.uint8))
    edge = ((a > 0.01) & (inner == 0)).astype(np.uint8)
    fixed = cv2.inpaint(rgb, edge, 5, cv2.INPAINT_TELEA)
    out = rgba.copy()
    out[..., :3] = fixed.astype(np.float32) / 255.0
    return out


def bleed(rgba, core=0.98, shrink=4, iters=16):
    a = rgba[..., 3]
    known = cv2.erode((a >= core).astype(np.uint8), np.ones((2 * shrink + 1,) * 2, np.uint8)).astype(np.float32)
    rgb = rgba[..., :3] * known[..., None]
    for _ in range(iters):
        num = cv2.blur(rgb, (3, 3))
        den = cv2.blur(known, (3, 3))
        grow = (known == 0) & (den > 0)
        rgb[grow] = num[grow] / den[grow][:, None]
        known[grow] = 1.0
    out = rgba.copy()
    out[..., :3] = np.where(known[..., None] > 0, rgb, rgba[..., :3])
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


def soft_shadow(canvas, layer, x, y, offset=(6, 12), blur=8, opacity=0.4, only_below=None):
    h, w = layer.shape[:2]
    sh = np.zeros((CH, CW), np.float32)
    sx, sy = x + offset[0], y + offset[1]
    y0, y1 = max(sy, 0), min(sy + h, CH)
    x0, x1 = max(sx, 0), min(sx + w, CW)
    if x0 < x1 and y0 < y1:
        sh[y0:y1, x0:x1] = layer[y0 - sy:y1 - sy, x0 - sx:x1 - sx, 3]
    sh = cv2.GaussianBlur(sh, (0, 0), blur) * opacity
    if only_below is not None:
        sh[:only_below] = 0
    canvas *= (1 - sh[..., None])


def sticker(rgba, border=12, shadow=(10, 12), shadow_blur=9, shadow_op=0.35):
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

    # ---------- top: p6 heads, clipped at the fence ----------
    p6 = load_rgba(f"{WK}/p6_x4_cut.png", f"{WK}/p6_x4.png")
    p6[..., 3] = refine_edge(clean_alpha(p6[..., 3], keep_ratio=0.01), erode=2, blur=1.0)
    p6 = grade(bleed(decontaminate(p6)), contrast=1.06, sat=1.1, bright=1.02)

    body_s = resize(p6, P6_SCALE)
    ax, ay = P6_ANCHOR_NATIVE
    cx, cy = P6_ANCHOR_CANVAS
    px = int(cx - ax * 4 * P6_SCALE)
    py = int(cy - ay * 4 * P6_SCALE)
    print("p6 paste", px, py, "size", body_s.shape[1], body_s.shape[0])
    # heads/shoulders only — clean cut at the fence rail
    paste(canvas, body_s, px, py, clip_bottom=FENCE_TOP)

    # local hand cutout as its own layer (aligned to p6, then shifted onto the rail)
    hand = np.asarray(Image.open(f"{WK}/hand_soft.png").convert("RGBA")).astype(np.float32) / 255.0
    ox, oy = [int(v) for v in open(f"{WK}/hand_soft_origin.txt").read().split(",")]
    hand_s = resize(hand, HAND_SCALE)
    him = Image.fromarray((hand_s * 255).astype(np.uint8), "RGBA").rotate(
        HAND_ROTATE, expand=True, resample=Image.BICUBIC
    )
    hand_r = np.asarray(him).astype(np.float32) / 255.0
    # place by the fist's natural canvas point, then nudge onto the rail
    # natural fist centre in canvas coords (before shift)
    nat_cx = px + (ox + hand.shape[1] / 2) * P6_SCALE
    nat_cy = py + (oy + hand.shape[0] / 2) * P6_SCALE
    hx = int(nat_cx + HAND_SHIFT_X - hand_r.shape[1] / 2)
    hy = int(nat_cy + HAND_SHIFT_Y - hand_r.shape[0] / 2)
    print("hand layer", hx, hy, hx + hand_r.shape[1], hy + hand_r.shape[0],
          "nat", round(nat_cx), round(nat_cy))
    HAND_LAYER = (hand_r, hx, hy)

    # ---------- bottom left: pair sticker flush on left edge ----------
    p2 = load_rgba(f"{WK}/p2_cut.png", f"{WK}/photos/p2.jpg")
    hs_a = load_rgba(f"{WK}/p2_cut_hs.png")[..., 3]
    cols = np.arange(p2.shape[1])[None, :]
    p2[..., 3] = np.where(cols < 400, hs_a, np.where(cols >= 440, p2[..., 3], np.maximum(hs_a, p2[..., 3])))
    p2[..., 3] = refine_edge(clean_alpha(p2[..., 3], keep_ratio=0.05), erode=0, blur=0.6)
    ys, xs = np.nonzero(p2[..., 3] > 0.05)
    p2 = p2[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    p2 = grade(decontaminate(p2), contrast=1.06, sat=1.08, bright=1.03)
    a2 = p2[..., 3] > 0.5
    rows = np.arange(int(a2.shape[0] * 0.25), int(a2.shape[0] * 0.97))
    left = np.array([np.argmax(a2[r]) for r in rows], np.float32)
    m = np.polyfit(rows, left, 1)[0]
    im2 = Image.fromarray((p2 * 255).astype(np.uint8), "RGBA").rotate(
        -np.degrees(np.arctan(m)), expand=True, resample=Image.BICUBIC
    )
    p2 = np.asarray(im2).astype(np.float32) / 255.0
    ys, xs = np.nonzero(p2[..., 3] > 0.5)
    p2 = p2[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    a2 = p2[..., 3] > 0.5
    rows = np.arange(int(a2.shape[0] * 0.25), int(a2.shape[0] * 0.97))
    edge_x = int(np.percentile([np.argmax(a2[r]) for r in rows], 95))
    s2 = PAIR_H / p2.shape[0]
    p2s = resize(p2, s2)
    bx, by = -int(edge_x * s2) - 3, 1700 - p2s.shape[0]
    print("pair box", bx, by, bx + p2s.shape[1], by + p2s.shape[0])
    for L, dx, dy in sticker(p2s):
        paste(canvas, L, bx + dx, by + dy)

    # ---------- bottom right: bride full length ----------
    p4 = load_rgba(f"{WK}/p4_cut.png", f"{WK}/photos/p4.jpg")
    p4[..., 3] = refine_edge(clean_alpha(p4[..., 3], keep_ratio=0.05), erode=1, blur=0.6)
    ys, xs = np.nonzero(p4[..., 3] > 0.05)
    p4 = p4[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    p4 = grade(decontaminate(p4), contrast=1.05, sat=1.0, bright=1.02)
    s4 = 580 / p4.shape[0]
    p4s = resize(p4, s4)
    rx, ry = 1330 - p4s.shape[1], 1745 - p4s.shape[0]
    print("bride box", rx, ry, rx + p4s.shape[1], ry + p4s.shape[0])
    for L, dx, dy in sticker(p4s):
        paste(canvas, L, rx + dx, ry + dy)

    # only the part that was cut off by the rail — seamless continuation as a new layer
    hs, hx, hy = HAND_LAYER
    rows = np.arange(hs.shape[0])[:, None]
    cross = hs.copy()
    cross[..., 3] *= np.clip((hy + rows - (FENCE_TOP - 1)) / 2.5, 0, 1)
    soft_shadow(canvas, cross, hx, hy, offset=(4, 8), blur=6, opacity=0.32, only_below=FENCE_TOP)
    paste(canvas, cross, hx, hy)
    print("hand cross px", int((cross[..., 3] > 0.05).sum()),
          "y", hy, "→", hy + hs.shape[0])

    out = (canvas.clip(0, 1) * 255).round().astype(np.uint8)
    Image.fromarray(out).save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()

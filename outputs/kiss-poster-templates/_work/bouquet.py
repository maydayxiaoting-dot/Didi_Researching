import numpy as np, cv2
from PIL import Image, ImageDraw

WK = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates/_work"

POLY = [(240, 84), (278, 148), (300, 152), (342, 172), (362, 188), (400, 200), (418, 206),
        (434, 236), (470, 246), (520, 246), (552, 262), (562, 300), (548, 342), (548, 400),
        (540, 470), (540, 528), (478, 566), (474, 638), (430, 616), (378, 614), (356, 606),
        (346, 662), (304, 760), (300, 840), (296, 886), (200, 896), (172, 884), (146, 824),
        (146, 700), (150, 620), (168, 540), (140, 516), (96, 516), (88, 456), (50, 336),
        (58, 250), (78, 186), (108, 166), (160, 162), (200, 166), (214, 136)]


def build():
    rgb = np.array(Image.open(f"{WK}/bq_x4.png").convert("RGB"))
    h, w = rgb.shape[:2]
    poly = Image.new("L", (w, h), 0)
    ImageDraw.Draw(poly).polygon(POLY, fill=255)
    poly = np.array(poly) > 0

    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    hue = hsv[..., 0] * 360 / 255
    sat = hsv[..., 1] / 255
    val = hsv[..., 2] / 255
    yy, xx = np.mgrid[0:h, 0:w]
    curtain = (hue >= 12) & (hue < 42) & (sat >= 0.05) & (sat < 0.21) & (val > 0.70) & (val < 0.93)
    skin = (hue < 28) & (sat >= 0.18) & (val > 0.55)
    green = (hue >= 65) & (hue <= 190) & (sat > 0.12)
    suit = (xx > 500) & (yy < 310) & ~green
    veil = (yy > 640) & (sat < 0.12) & (val > 0.72)
    left = (xx < 125) | ((xx < 190) & (yy > 480))
    beige = left & (hue >= 8) & (hue < 45) & (sat < 0.34) & (val > 0.5)
    keep = ~(curtain | skin | suit | veil | beige) & poly

    k = keep.astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(k, 8)
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    k = (lab == big).astype(np.uint8)
    inv = 1 - k
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 900 and st[i, cv2.CC_STAT_LEFT] > 0:
            k[lab == i] = 1
    k &= poly.astype(np.uint8)
    a = cv2.GaussianBlur((k * 255).astype(np.float32), (0, 0), 1.3)
    a = np.clip((a - 40) * 255 / 175, 0, 255).astype(np.uint8)
    out = np.dstack([rgb, a])
    Image.fromarray(out, "RGBA").save(f"{WK}/bq_rgba.png")
    return out


if __name__ == "__main__":
    o = build()
    rgba = Image.fromarray(o, "RGBA")
    for name, col in (("dark", (40, 40, 40)), ("red", (170, 40, 35))):
        bg = Image.new("RGBA", rgba.size, col + (255,))
        bg.alpha_composite(rgba)
        bg.convert("RGB").save(f"{WK}/bq_on_{name}.png")
    print("ok")

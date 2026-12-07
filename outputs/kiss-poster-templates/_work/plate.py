"""Clean plate for the 2005 It Started with a Kiss poster (680x1000 TVDB 99071-2).
All filled pixels are copied from real pixels of the original poster."""
import cv2
import numpy as np
from PIL import Image

BASE = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates"
SRC = f"{BASE}/09-classic-poster-hires.jpg"
OUT = f"{BASE}/_work/plate.png"

orig = np.array(Image.open(SRC).convert("RGB")).astype(np.float32)
H, W, _ = orig.shape

P = 24.75          # plank period (gap centres at G0 + k*P)
G0 = 9.0
FENCE_TOP = 564    # first row of real fence / shutter content
ROW_A, ROW_B = 556, 860
EDGE = 841         # fence bottom edge rows EDGE..ROW_B come from plank 0
CX = 985           # window mirror: x' = CX - x


def g(k):
    return G0 + k * P


def plank_range(k):
    return int(np.ceil(g(k))), min(int(np.ceil(g(k + 1))), W)


def sample_cols(img, xs, y0, y1):
    xs = np.asarray(xs, np.float32)
    x0 = np.clip(np.floor(xs).astype(int), 0, W - 1)
    t = (xs - np.floor(xs))[None, :, None]
    a = img[y0:y1, x0]
    b = img[y0:y1, np.minimum(x0 + 1, W - 1)]
    return a * (1 - t) + b * t


def copy_plank_cols(dst, src_img, k_dst, k_src, flip, xa, xb, y0, y1):
    xs = np.arange(xa, xb, dtype=np.float32)
    u = xs - g(k_dst)
    s = g(k_src) + (P - u if flip else u)
    dst[y0:y1, xa:xb] = sample_cols(src_img, s, y0, y1)


# vertical light profile from the always-clean columns 0..27
prof = cv2.GaussianBlur(orig[:, 0:28].mean(axis=1, keepdims=True), (1, 37), 0)[:, 0]


def vfill(img, xa, xb, r0, r1=EDGE, blend=6, ramp=0.5):
    """Rows r0..r1 <- rows above in the same columns, with the original light ramp."""
    s = r1 - r0
    src = img[r0 - s:r0, xa:xb].copy()
    gain = prof[r0:r1] / np.maximum(prof[r0 - s:r0], 1)
    src *= (1 + ramp * (gain - 1))[:, None, :]
    a = np.ones(s, np.float32)
    a[:blend] = np.linspace(0, 1, blend + 2)[1:-1]
    img[r0:r1, xa:xb] = img[r0:r1, xa:xb] * (1 - a[:, None, None]) + src * a[:, None, None]


# ---------------- 1. library: repair planks 0, 1, 13 ----------------
lib = orig.copy()
vfill(lib, 28, 34, 776)                    # plank 0 right edge under the left tag
xa, xb = plank_range(1); vfill(lib, xa, xb, 764)   # plank 1 under the left tag
xa, xb = plank_range(13); vfill(lib, xa, xb, 779)  # plank 13 under boy tag + shadow
for k in (1, 13):
    xa, xb = plank_range(k)
    copy_plank_cols(lib, orig, k, 0, False, xa, xb, EDGE, ROW_B)

C = lib.copy()

# ---------------- 2. plank zone fills ----------------
rng = np.random.default_rng(7)
variants = [(0, False), (0, True), (1, False), (1, True), (13, False), (13, True)]
choice = {}
prev = None
for k in list(range(2, 13)) + list(range(15, 28)):
    if k == 15:
        prev = None
    banned = {prev}
    if k == 2:
        banned.add(1)
    if k == 12:
        banned.add(13)
    while True:
        v = variants[rng.integers(len(variants))]
        if v[0] not in banned:
            break
    choice[k] = v
    prev = v[0]

for k in range(2, 13):                      # Z1: full height
    xa, xb = plank_range(k)
    copy_plank_cols(C, lib, k, *choice[k], xa, xb, ROW_A, ROW_B)

xa, xb = plank_range(14)                    # plank 14: own rows, crouching-man tag removed
vfill(C, xa, xb, 766, ramp=0.0)
copy_plank_cols(C, orig, 14, 0, False, xa, xb, EDGE, ROW_B)

for k in range(15, 28):                     # Z2: below the window
    xa, xb = plank_range(k)
    copy_plank_cols(C, lib, k, *choice[k], xa, xb, 681, ROW_B)

for k in range(24, 28):                     # Z3: right of the window
    xa, xb = plank_range(k)
    xa = max(xa, 622)
    if xa < xb:
        copy_plank_cols(C, lib, k, *choice[k], xa, xb, ROW_A, 681)

# ---------------- 3. window ----------------
Wn = orig.copy()
# shutter top rail (horizontal) and reveal top (vertical)
Wn[564:572, 397:425] = orig[564:572, 367:395]
Wn[564:572, 425:438] = orig[607:615, 425:438]
# slats + stile + reveal under the finger: 6 slat periods (7.15 px) lower, feathered bottom
Wn[572:604, 375:438] = orig[615:647, 375:438]
for i, a in enumerate(np.linspace(1, 0, 8)[1:-1]):
    r = 598 + i
    Wn[r, 375:438] = a * orig[r + 43, 375:438] + (1 - a) * orig[r, 375:438]
# white frame
Wn[564:600, 438:445] = orig[601:637, 438:445]
# left pane under the finger: mirrored visible right pane
for x in range(451, 486):
    Wn[FENCE_TOP:600, x] = orig[FENCE_TOP:600, CX - x]
Wn[564:600, 445:451] = Wn[564:600, 452:458]
# mullion under the finger
Wn[FENCE_TOP:584, 486:500] = orig[FENCE_TOP + 26:584 + 26, 486:500]
# sill under the crouching man's head
for x in range(443, 500):
    Wn[680:691, x] = orig[680:691, 420 + (x - 443) % 23]

C[FENCE_TOP:681, 363:493] = Wn[FENCE_TOP:681, 363:493]
C[681:691, 412:493] = Wn[681:691, 412:493]
for x in range(493, 623):
    C[FENCE_TOP:681, x] = C[FENCE_TOP:681, CX - x]
for x in range(493, 574):
    C[681:691, x] = C[681:691, CX - x]

# ---------------- 4. white backdrop and fence top feather ----------------
C[:560] = 255.0
base = C[FENCE_TOP].copy()
for i, w in enumerate([0.9, 0.7, 0.5, 0.3]):
    C[560 + i] = w * 255.0 + (1 - w) * base
C[ROW_B:] = 255.0

out = np.clip(C, 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT)
print("saved", OUT)

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from simple_lama_inpainting import SimpleLama

BASE = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates"
SRC = f"{BASE}/09-classic-poster-hires.jpg"
OUT = f"{BASE}/_work/clean3-out.png"
MASK_OUT = f"{BASE}/_work/mask3.png"
LAMA_OUT = f"{BASE}/_work/lama-raw3.png"

img = Image.open(SRC).convert("RGB")
W, H = img.size
arr = np.array(img).astype(np.uint8)

TOP_END = 561
arr[0:TOP_END, :, :] = 255  # pure-white studio backdrop (sampled corners = 255)

boxes = [
    (78, 540, 200, 862),    # girl in black
    (188, 470, 316, 866),   # boy in white
    (355, 515, 506, 600),   # boy's pointing hand at fence edge
    (380, 650, 532, 876),   # crouching man
    (498, 548, 608, 876),   # woman in blue
    (582, 548, 680, 876),   # man with bicycle
    (20, 768, 348, 826),    # name tag L
    (348, 768, 680, 826),   # name tag R
    (150, 852, 550, 1000),  # title block
]
mask_img = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(mask_img)
for b in boxes:
    d.rectangle(b, fill=255)
mask_img = mask_img.filter(ImageFilter.MaxFilter(7))
mask_arr = np.array(mask_img); mask_arr[:TOP_END,:] = 0; mask_img = Image.fromarray(mask_arr)
mask_img.save(MASK_OUT)
m = np.array(mask_img).astype(np.float32) / 255.0  # 1 = fill here
known0 = (m < 0.5).astype(np.float32)

lama = SimpleLama()
lama_res = np.array(lama(Image.fromarray(arr), mask_img).convert("RGB")).astype(np.float32)
Image.fromarray(lama_res.clip(0, 255).astype(np.uint8)).save(LAMA_OUT)

# --- low-frequency colour: multi-scale normalized fill from known pixels ---
base = arr.astype(np.float32)
known = known0.copy()
for s in [96, 48, 24, 12, 6, 3]:
    num = cv2.GaussianBlur(base * known[..., None], (0, 0), s)
    den = cv2.GaussianBlur(known, (0, 0), s)[..., None]
    est = num / np.maximum(den, 1e-6)
    ok = den[..., 0] > 1e-3
    fill = (known[..., None] < 0.5) & ok[..., None]
    base = np.where(fill, est, base)
    known = np.maximum(known, ok.astype(np.float32) * (1 - known))
    known = np.maximum(known, known0)
low = cv2.GaussianBlur(base, (0, 0), 10)

# --- high-frequency detail from LaMa (texture/edges) ---
lama_low = cv2.GaussianBlur(lama_res, (0, 0), 10)
detail = lama_res - lama_low

filled = np.clip(low + detail, 0, 255)
out = arr.astype(np.float32) * (1 - m[..., None]) + filled * m[..., None]
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(OUT)
print("saved", OUT)

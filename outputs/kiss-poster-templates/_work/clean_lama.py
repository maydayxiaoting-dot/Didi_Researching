import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from simple_lama_inpainting import SimpleLama

BASE = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates"
SRC = f"{BASE}/09-classic-poster-hires.jpg"
OUT = f"{BASE}/_work/lama-out.png"
MASK_OUT = f"{BASE}/_work/mask.png"

img = Image.open(SRC).convert("RGB")
W, H = img.size  # 680 x 1000
arr = np.array(img).astype(np.uint8)

# 1) upper backdrop: sampled corners are pure 255 white -> fill directly
TOP_END = 561
arr[0:TOP_END, :, :] = 255

# 2) LaMa on fence zone: sticker cutouts, pointing hand, name tags, title
lama_boxes = [
    (78, 540, 200, 862),    # girl in black
    (188, 470, 316, 866),   # boy in white
    (355, 515, 506, 600),   # boy hand over fence edge
    (380, 650, 532, 876),   # crouching man
    (498, 548, 608, 876),   # woman in blue
    (582, 548, 668, 876),   # man with bicycle
    (20, 768, 348, 826),    # name tag L
    (348, 768, 680, 826),   # name tag R
    (150, 852, 550, 1000),  # title block
]
mask = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(mask)
for b in lama_boxes:
    d.rectangle(b, fill=255)
mask = mask.filter(ImageFilter.MaxFilter(7))
mask.save(MASK_OUT)

lama_in = Image.fromarray(arr)
lama = SimpleLama()
res = lama(lama_in, mask).convert("RGB")

m = np.array(mask).astype(np.float32)[..., None] / 255.0
o = arr.astype(np.float32)
r = np.array(res).astype(np.float32)
out = (o * (1 - m) + r * m).clip(0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT)
print("saved", OUT)

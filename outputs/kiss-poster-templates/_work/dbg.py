import numpy as np
from PIL import Image, ImageDraw
from simple_lama_inpainting import SimpleLama
img = Image.open("09-classic-poster-hires.jpg").convert("RGB")
m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rectangle((300,300,380,380), fill=255)
lama = SimpleLama()
r = lama(img, m)
print("result mode/size", r.mode, r.size)
o=np.array(img).astype(float); rr=np.array(r.convert("RGB")).astype(float)
print("outside mask diff", np.abs(o-rr)[~(np.array(m)>0)].mean())
print("inside orig mean", o[300:380,300:380].mean(axis=(0,1)), "inside result", rr[300:380,300:380].mean(axis=(0,1)))

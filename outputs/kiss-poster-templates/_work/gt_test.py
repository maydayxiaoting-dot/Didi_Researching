import numpy as np
from PIL import Image, ImageDraw
from simple_lama_inpainting import SimpleLama
img = Image.open("09-classic-poster-hires.jpg").convert("RGB")
o = np.array(img).astype(float)
lama = SimpleLama()
for name,(x0,y0,x1,y1) in {"fenceA":(200,600,280,680),"fenceB":(380,700,440,800),"fenceC":(20,620,60,760)}.items():
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rectangle((x0,y0,x1,y1), fill=255)
    r = np.array(lama(img, m).convert("RGB")).astype(float)
    t = o[y0:y1,x0:x1].reshape(-1,3); p = r[y0:y1,x0:x1].reshape(-1,3)
    print(name, "truth", t.mean(0).round(1), "lama", p.mean(0).round(1), "MAE", np.abs(t-p).mean().round(1))

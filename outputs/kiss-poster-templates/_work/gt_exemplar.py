import sys, time, numpy as np
sys.path.insert(0,'_work')
from PIL import Image
from exemplar import exemplar_fill
img = np.array(Image.open("09-classic-poster-hires.jpg").convert("RGB"))
for name,(x0,y0,x1,y1) in {"fenceA":(200,600,280,680),"fenceB":(380,700,440,800),"fenceC":(20,620,60,760)}.items():
    hole = np.zeros(img.shape[:2], bool); hole[y0:y1,x0:x1]=True
    t=time.time(); r = exemplar_fill(img, hole); dt=time.time()-t
    tr = img[y0:y1,x0:x1].reshape(-1,3).astype(float); p = r[y0:y1,x0:x1].reshape(-1,3).astype(float)
    print(name, "MAE", np.abs(tr-p).mean().round(1), "time", round(dt,1), flush=True)

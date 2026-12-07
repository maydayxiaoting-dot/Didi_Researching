import sys
from PIL import Image, ImageDraw
src, x0,y0,x1,y1, s, out = sys.argv[1], *map(int,sys.argv[2:7]), sys.argv[7]
im = Image.open(src).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s), Image.NEAREST)
d = ImageDraw.Draw(im)
for x in range((x0//10)*10, x1, 10):
    if x<x0: continue
    X=(x-x0)*s; c=(0,200,255) if x%50==0 else (0,120,160)
    if x%50==0 or s>=4: d.line([(X,0),(X,im.height)], fill=c, width=1)
    if x%50==0: d.text((X+2,2), str(x), fill=(0,0,255))
for y in range((y0//10)*10, y1, 10):
    if y<y0: continue
    Y=(y-y0)*s; c=(255,200,0) if y%50==0 else (160,120,0)
    if y%50==0 or s>=4: d.line([(0,Y),(im.width,Y)], fill=c, width=1)
    if y%50==0: d.text((2,Y+2), str(y), fill=(255,0,0))
im.save(out)

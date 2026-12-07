import sys
import time
import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

MODEL = "/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching/outputs/kiss-poster-templates/_work/RealESRGAN_x4plus.pth"


def esrgan_x4(img, tile=160, pad=12):
    model = ModelLoader().load_from_file(MODEL).model.eval()
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    H, W, _ = a.shape
    out = np.zeros((H * 4, W * 4, 3), np.float32)
    t0 = time.time()
    with torch.no_grad():
        for y in range(0, H, tile):
            for x in range(0, W, tile):
                y0, x0 = max(y - pad, 0), max(x - pad, 0)
                y1, x1 = min(y + tile + pad, H), min(x + tile + pad, W)
                t = torch.from_numpy(a[y0:y1, x0:x1].transpose(2, 0, 1)).unsqueeze(0)
                r = model(t)[0].numpy().transpose(1, 2, 0)
                yy, xx = (y - y0) * 4, (x - x0) * 4
                hh, ww = (min(y + tile, H) - y) * 4, (min(x + tile, W) - x) * 4
                out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[yy:yy + hh, xx:xx + ww]
        print("esrgan", img.size, round(time.time() - t0, 1), "s", flush=True)
    return Image.fromarray((out.clip(0, 1) * 255).round().astype(np.uint8))


if __name__ == "__main__":
    src, box, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(src).convert("RGB")
    if box != "full":
        im = im.crop(tuple(int(v) for v in box.split(",")))
    esrgan_x4(im).save(dst)
    print("saved", dst)

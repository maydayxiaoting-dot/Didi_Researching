import time
import cv2
import numpy as np


def exemplar_fill(img_u8, hole, half=4, blk=1):
    """Onion-peel exemplar fill. img_u8: HxWx3 uint8, hole: HxW bool (True = fill).
    Copies source patches only from known pixels (exact pixel values from the original)."""
    H, W = hole.shape
    P = half
    k = 2 * half + 1
    I = np.pad(img_u8.astype(np.float32), ((P, P), (P, P), (0, 0)), mode="constant")
    known = np.pad((~hole).astype(np.uint8), P, mode="constant", constant_values=0)
    hole_p = known == 0
    t0 = time.time()
    it = 0
    while True:
        Hk = (known == 0)
        if not Hk.any():
            break
        frontier = Hk & (cv2.dilate(known, np.ones((3, 3), np.uint8)) > 0)
        ys, xs = np.nonzero(frontier)
        if len(ys) == 0:
            break
        conf = cv2.boxFilter(known.astype(np.float32), -1, (k, k), normalize=False)
        idx = np.argmax(conf[ys, xs])
        y, x = int(ys[idx]), int(xs[idx])  # padded coords
        # template window: top-left (y-P, x-P) in padded coords
        ty0, tx0 = y - P, x - P
        if ty0 < 0 or tx0 < 0 or ty0 + k > I.shape[0] or tx0 + k > I.shape[1]:
            known[y, x] = 1
            I[y, x] = 255
            continue
        templ = I[ty0:ty0 + k, tx0:tx0 + k].copy()
        tmask = known[ty0:ty0 + k, tx0:tx0 + k].astype(np.float32)
        src = I.copy()
        src[hole_p] = 0
        res = cv2.matchTemplate(src, templ, cv2.TM_SQDIFF, mask=np.dstack([tmask] * 3))
        # res shape (Hp-k+1, Wp-k+1); valid only where full window is known
        valid_full = cv2.erode(known, np.ones((k, k), np.uint8), anchor=(P, P)) > 0
        vf = valid_full[: res.shape[0], : res.shape[1]]
        res = np.where(vf, res, np.inf)
        j = int(np.argmin(res))
        bi, bj = divmod(j, res.shape[1])
        # source window top-left = (bi, bj) padded; centre (bi+P, bj+P)
        dy = (bi + P) - y
        dx = (bj + P) - x
        # fill a block around (y,x) at hole pixels
        r = blk
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if 0 <= yy < I.shape[0] and 0 <= xx < I.shape[1] and known[yy, xx] == 0:
                    sy, sx = yy + dy, xx + dx
                    if 0 <= sy < I.shape[0] and 0 <= sx < I.shape[1] and known[sy, sx] == 1:
                        I[yy, xx] = I[sy, sx]
                        known[yy, xx] = 1
        it += 1
        if it % 500 == 0:
            print("iter", it, "left", int((known == 0).sum()), "t", round(time.time() - t0, 1), flush=True)
    out = I[P:P + H, P:P + W]
    return np.clip(out, 0, 255).astype(np.uint8)

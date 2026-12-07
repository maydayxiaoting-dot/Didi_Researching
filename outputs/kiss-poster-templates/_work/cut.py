from rembg import remove, new_session
from PIL import Image
s = new_session("isnet-general-use")
for n in ["p2","p3","p4","p5"]:
    im = Image.open(f"_work/photos/{n}.jpg").convert("RGB")
    out = remove(im, session=s, post_process_mask=True)
    out.save(f"_work/{n}_cut.png"); print(n, out.size, flush=True)

import sys, runpy
W, SCRIPT, FR = sys.argv[1:4]
sys.argv = ["compose.py", W, "x.mp4", "0", "5941"]
g = runpy.run_path(SCRIPT, run_name="compose_mod")
from PIL import Image
for f in [int(x) for x in FR.split(",")]:
    ren = Image.open(W + "/render_full/%05d.jpg" % (f + 1)).convert("RGB")
    g["compose"](f, g["grab"](f), ren).save(W + "/_chk3/lab_%05d.jpg" % f, quality=88)
print("OK", flush=True)

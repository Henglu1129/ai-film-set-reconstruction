import sys, runpy
W, SCRIPT, TAG = sys.argv[1:4]
sys.argv = ["compose.py", W, "x.mp4", "0", "5941"]
g = runpy.run_path(SCRIPT, run_name="compose_mod")
from PIL import Image
for k, s in enumerate(g["SEAMS"]):
    f = s[0]; ren = Image.open(W + "/render_full/%05d.jpg" % (f + 1)).convert("RGB")
    g["compose"](f, g["grab"](f), ren, freeze=(k, s, g["grab"](s[3]), g["grab"](s[4]))).save(W + "/_freeze_%s_%d.jpg" % (TAG, k + 1), quality=92)
print("STILLS DONE", flush=True)

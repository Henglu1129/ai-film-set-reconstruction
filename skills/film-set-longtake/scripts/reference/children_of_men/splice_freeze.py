# 只重做 5 处定格画面：解码 v2 无声成片，替换定格帧，重新编码，再混音
import sys, runpy, subprocess
W, SRC, OUT, FINAL, SCRIPT = sys.argv[1:6]
sys.argv = ["compose.py", W, OUT, "0", "5941"]
g = runpy.run_path(SCRIPT, run_name="compose_mod")
compose, SEAMS, grab, FREEZE = g["compose"], g["SEAMS"], g["grab"], g["FREEZE"]
from PIL import Image
FFM = g["FFM"]; Wd, H = g["Wd"], g["H"]
TB = g["TITLE"].convert("RGB").tobytes()  # 顶部标题条整行替换
rep = {}
for k, s in enumerate(SEAMS):
    f = s[0]
    ren = Image.open(W + "/render_full/%05d.jpg" % (f + 1)).convert("RGB")
    fz = compose(f, grab(f), ren, freeze=(k, s, grab(s[3]), grab(s[4]))).tobytes()
    st = f + FREEZE * k
    for i in range(FREEZE): rep[st + i] = fz
    Image.frombytes("RGB", (Wd, H), fz).save(W + "/_freeze_v4_%d.jpg" % (k + 1), quality=92)
print("freezes ready", sorted(rep)[::60], flush=True)
dec = subprocess.Popen([FFM, "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen([FFM, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (Wd, H), "-r", "24000/1001", "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
fb = Wd * H * 3; i = 0
while True:
    b = dec.stdout.read(fb)
    if len(b) < fb: break
    if i in rep: enc.stdin.write(rep[i])
    else: enc.stdin.write(TB + b[len(TB):])
    i += 1
    if i % 500 == 0: print("f", i, flush=True)
enc.stdin.close(); enc.wait()
print("ENCODED", i, flush=True)
g["mux_audio"](OUT, FINAL)
print("ALLDONE", flush=True)

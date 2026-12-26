"""python3 compare_pdf.py take.mp4 qa_dir out.pdf T0 [notes.json]
Match zero-based take frames with chk_XXXXX.jpg, using real presentation timestamps.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont

take, qa, out, start = sys.argv[1:5]
notes = json.loads(Path(sys.argv[5]).read_text()) if len(sys.argv) > 5 else {}
shots = sorted((int(p.stem[4:]), p) for p in Path(qa).glob("chk_*.jpg"))
if not shots:
    raise SystemExit("No chk_*.jpg frames")
meta = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams",
    "v:0", "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", take]))
pts = [float(row["best_effort_timestamp_time"]) for row in meta["frames"]]
if shots[0][0] < 0 or shots[-1][0] >= len(pts):
    raise ValueError("QA frame outside take")
def font(size):
    options = [(os.environ.get("FILM_QA_FONT"), 0),
               ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
               ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2)]
    for name, idx in options:
        if name and Path(name).is_file():
            return ImageFont.truetype(name, size, index=idx)
    raise FileNotFoundError("Set FILM_QA_FONT to a Simplified Chinese font")
title, note = font(25), font(21)
pages = []
with tempfile.TemporaryDirectory() as tmp:
    # One sequential decode per review. Do not reuse identically numbered frames from other films.
    expr = "+".join(f"eq(n\\,{f})" for f, _ in shots)
    subprocess.run(["ffmpeg","-v","error","-nostdin","-i",take,"-map","0:v:0",
        "-vf",f"select={expr},scale=760:-2","-fps_mode","passthrough",
        "-q:v","2",tmp+"/%06d.jpg"],check=True)
    for i,(f,path) in enumerate(shots):
        if i % 8 == 0:
            page = Image.new("RGB",(1580,3148),(245,243,238))
            pages.append(page)
            draw = ImageDraw.Draw(page)
            draw.text((30,30),f"同机位对照    原片  /  还原    第 {i//8+1} 页",font=title,fill="#142028")
        y = 148 + 375*(i%8)
        t = float(start)+pts[f]-pts[0]
        draw.text((30,y-34),f"{int(t//60):02d}:{t%60:06.3f}  (f{f})",font=title,fill="#bb4b18")
        draw.text((790,y-30),notes.get(str(f),""),font=note,fill="#444444")
        for x,p in [(30,Path(tmp)/f"{i+1:06d}.jpg"),(790,path)]:
            with Image.open(p) as im:
                pic = ImageOps.contain(im.convert("RGB"),(760,329))
                page.paste(pic,(x+(760-pic.width)//2,y+(329-pic.height)//2))
pages[0].save(out,save_all=True,append_images=pages[1:],resolution=110)
print(out,len(pages),"pages")

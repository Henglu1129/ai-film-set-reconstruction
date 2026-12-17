"""Review a video by decoded frame number. Requires ffmpeg, ffprobe and Pillow."""
import argparse, csv, json, subprocess, shutil
from pathlib import Path
from PIL import Image, ImageDraw

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path)
    p.add_argument('out',type=Path)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--frames',nargs='+',type=int)
    g.add_argument('--span',nargs=3,type=int,metavar=('FIRST','LAST','STEP'))
    p.add_argument('--crop',type=int,nargs=4,metavar=('X','Y','WIDTH','HEIGHT'))
    p.add_argument('--width',type=int,default=480)
    p.add_argument('--cols',type=int,default=3)
    p.add_argument('--save-frames',action='store_true')
    a=p.parse_args()
    if not a.video.is_file() or a.out.exists(): p.error("Need a readable video and a new destination")
    if not all(shutil.which(k) for k in ['ffmpeg','ffprobe']):p.error("Install ffmpeg and ffprobe")
    if a.span:
        start,end,step=a.span
        if not 0<=start<=end or step<=0:p.error("Invalid span")
        frames=range(start,end+1,step)
    else: frames=sorted(set(a.frames))
    if not 1<=len(frames)<=120 or frames[0]<0 or not 128<=a.width<=1280 or not 1<=a.cols<=8:
        p.error("Use 1–120 frames, 128–1280 px width and 1–8 columns")
    frames=list(frames)
    src=str(a.video.resolve())
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=sample_aspect_ratio,color_transfer:stream_side_data=rotation','-of','json',src]))
    s=data['streams'][0]
    if s.get('sample_aspect_ratio') not in (None,'1:1','N/A','0:1'):
        p.error("Normalize to square pixels first")
    if s.get('color_transfer') in ('smpte2084','arib-std-b67'):
        p.error("Use a color-managed SDR review proxy for HDR")
    a.out.mkdir(parents=True,exist_ok=False)
    # Decode from the start to keep n stable for B-frames and VFR. No time-based seeking.
    expr='+'.join('eq(n\\,%d)'%i for i in frames)
    result=subprocess.run(['ffmpeg','-nostdin','-v','info','-nostats','-xerror','-n','-i',src,'-map','0:v:0',
        '-vf',"select="+expr+",showinfo",'-fps_mode','passthrough','-frames:v',str(len(frames)),
        '-start_number','0',str(a.out/'pick_%03d.png')],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
    if result.returncode: raise RuntimeError(result.stderr[-1300:])
    import re
    pts=re.findall(r'showinfo[^\n]*?\bn:\s*\d+\s+pts:\s*\S+\s+pts_time:\s*([^\s]+)',result.stderr)
    picks=sorted(a.out.glob('pick_*.png'))
    if len(picks)!=len(frames) or len(pts)<len(frames):
        raise ValueError('Requested frame missing or timestamp unavailable. Check video and range. Incomplete pick files are retained.')
    cols=min(a.cols,len(frames))
    canvas=None
    records=[]
    for i,(n,pt,fp) in enumerate(zip(frames,pts,picks)):
        with Image.open(fp) as raw:
            ow,oh=raw.size
            x,y,w,h=a.crop or (0,0,ow,oh)
            if x<0 or y<0 or w<1 or h<1 or x+w>ow or y+h>oh:
                raise ValueError("Crop outside decoded raster")
            scaled=round(a.width*h/w)
            if scaled<1 or scaled>3000:raise ValueError("Adjust crop or width")
            if canvas is None:
                sh=scaled+24
                dims=(cols*a.width,sh*((len(frames)+cols-1)//cols))
                if dims[0]*dims[1]>65000000: raise ValueError("Split into smaller review sheets")
                canvas=Image.new('RGB',dims,(21,25,27))
                pen=ImageDraw.Draw(canvas)
            if sh!=scaled+24:raise ValueError("Variable frame dimensions")
            im=raw.crop((x,y,x+w,y+h)).convert('RGB').resize((a.width,scaled),Image.Resampling.LANCZOS)
            left=i%cols*a.width
            top=i//cols*sh
            canvas.paste(im,(left,top))
            pen.text((left+5,top+scaled+4),f'f{n}   {pt}s',fill=(240,232,208))
        records.append([n,pt,ow,oh,x,y,w,h])
    canvas.save(a.out/'sheet.jpg',quality=95,subsampling=0)
    with (a.out/'frames.csv').open('x',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow('frame pts_seconds source_w source_h x y crop_w crop_h'.split())
        writer.writerows(records)
    for fp,n in zip(picks,frames):
        if a.save_frames:fp.rename(a.out/f'f{n:08d}.png')
        else:fp.unlink()  # only the scratch picks in this invocation's new folder
    print(a.out/'sheet.jpg')
if __name__=='__main__':main()

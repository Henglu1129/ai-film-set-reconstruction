# 成片合成：1080×1440 = 标题 96 + 原片 574 + 拍摄现场 630 + 字幕条 140；接缝定格 2.5 s（静音）
# 用法：python compose.py <work> <out.mp4> [起始take帧 结束take帧]   （Blender 自带 python + pylib(PIL,numpy)）
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W=sys.argv[1]; OUTMP4=sys.argv[2]
try: FA=int(sys.argv[3]) if len(sys.argv)>3 else 0; FB=int(sys.argv[4]) if len(sys.argv)>4 else 5941
except ValueError: FA,FB=0,5941
FFM="/opt/homebrew/bin/ffmpeg"
FN,FD=27021,1127; OFF=118; N=5941; FPS=24000/1001; FREEZE=60
FB_=W+"/fonts/NotoSansCJK-Bold.ttc"; FR_=W+"/fonts/NotoSansCJK-Regular.ttc"
_fc={}
def F(sz,b=True):
    k=(sz,b)
    if k not in _fc: _fc[k]=ImageFont.truetype(FB_ if b else FR_,sz,index=2)  # index 2 = 简体中文 SC 字形
    return _fc[k]
Wd,H=1080,1440; TOP=96; OH=574; SH=630; CAP=140; Y3=TOP+OH
SEGC=[(246,201,14),(236,98,160),(64,200,224),(120,206,96),(244,140,52),(160,120,240)]
SEGN=["第一段","第二段","第三段","第四段","第五段","第六段"]
SEGB=[0,2067,3077,3540,4186,5230,5941]
EQ=[["Doggicam 两轴移动车","Sparrow Head 400"]]*5+[["车外另一台摄影机"]]
def tsec(f): return 1570+(f+OFF)*FD/FN
def tc(f):
    m,s=divmod(tsec(f),60); return "%d:%02d"%(m,int(s))
def tf(s):
    m,x=s.split(':'); return int(round((int(m)*60+float(x)-1570)*FN/FD))-OFF
CAPS=[("车里闲聊","五个人开车去坎特伯雷，Julian 和 Theo 叙旧，用嘴传乒乓球。","摄影机吊在车顶横轨上，在前后排之间滑动、转向，轮流拍每个人。"),
      ("伏击","着火的车拦住去路，Luke 倒车逃命，人群和摩托手从林子里追出来。","摄影机滑到前排正中看挡风玻璃，再转向两侧车窗，跟住逼近的人群和摩托。"),
      ("Julian 中弹","Julian 中弹，Theo 踹开车门撞翻摩托，挡风玻璃被打裂。","摄影机在车厢中部快速甩向 Theo、后排和窗外，最后回到车头。"),
      ("掉头逃离","车掉头逃走，Julian 倒在 Theo 怀里失血。","摄影机停在车厢中部看向左侧，再转到车头对着 Luke。"),
      ("警察拦车","迎面来了警车，调头追上把车拦停，警察举枪逼近。","摄影机先看车头，再转向后排，最后跟着 Theo 移向车门。"),
      ("下车","Luke 枪杀了警察，众人上车逃走，留下路边的尸体。","摄影机离开车，由车外的另一台摄影机接手，看着车开走，再低头看向尸体。")]
SEAMS=[ # take帧, 手法说明, 资料依据, 接缝前take帧, 接缝后take帧
 (2067,"镜头猛摇过深色衣服，几帧又黑又糊，趁机接上第二段。","视效总监称全段共 5 处数字转场。",2060,2074),
 (3077,"中弹瞬间镜头猛甩，画面全糊，注意力又在枪声上，趁机换素材。","《美国摄影师》杂志写到，子弹击中处藏着一处无缝剪接。",3062,3086),
 (3540,"挡风玻璃正在碎裂，换素材后裂纹变了，看起来只像又碎了一层。","视效总监称全段共 5 处数字转场。",3538,3542),
 (4186,"镜头沿挡风玻璃边的车柱甩向车头，车柱和模糊扫过画面，趁机接上第五段。","视效总监称全段共 5 处数字转场。",4172,4194),
 (5230,"跟男人下车时，车门框黑边挡住两三帧，借此换到车外摄影机。","《美国摄影师》杂志写到，摄影机离开车、跟 Theo 下车处有一处无缝剪接。",5225,5236)]
HOWN=["快摇 + 深色衣服挡镜","中弹瞬间快甩","借挡风玻璃碎裂","沿车柱快甩","车门框挡镜"]
INSET_NOTE=["剪辑点前"]*5
CN="一二三四五"
INSET_NOTE2=["剪辑点后"]*5
SHOT=[("26:14.9","近景"),("26:19","中近景"),("26:24","全景"),("26:45","中景"),("27:09","中近景"),("27:41.1","远景"),("27:51","近景"),("27:56","中景"),
      ("28:08","远景"),("28:15","中景"),("28:23.3","中近景"),("28:27","中景"),("28:34","远景"),("28:37","近景"),("28:42.6","远景"),("28:44","中近景"),
      ("29:04","中景"),("29:09.5","远景"),("29:14","近景"),("29:24","中景"),("29:52","近景"),("29:53.1","中景"),("29:56","全景"),("30:13","近景")]
SHOT=[(tf(a),b) for a,b in SHOT]
def shot(f):
    s=SHOT[0][1]
    for a,b in SHOT:
        if f>=a: s=b
    return s
LAB={"rail":"可移动轨道","cabin":"半透明操作舱：遥控云台操作员","ledge":"车顶平台：导演、摄影指导、跟焦","head":"摄像机吊进车厢",
     "seat":"座椅可放倒，给摄影机让路","pod_r":"车尾车手（倒车时开）","pod_f":"车头趴着开车的特技车手","ws":"挡风玻璃可翻开","op":"车外：另一台摄影机接手"}
SCHED=[("26:15","27:34.9",["rail","cabin","ledge","head","seat","pod_r","pod_f","ws"]),("27:50","27:58",["pod_r","pod_f"]),("28:24","28:32",["head","rail"]),
       ("28:43","28:51",["seat"]),("29:10","29:22",["ledge","cabin"]),("29:53.2","30:00",["op"])]
SCHED=[(tf(a),tf(b),k) for a,b,k in SCHED]
traj=json.load(open(W+"/cfg/traj_v3.json")); CX=np.array(traj["cam"]["x"]); CY=np.array(traj["cam"]["y"]); CYAW=np.array(traj["cam"]["yaw"])
CARV=np.array(traj["car"]["v"]); 
# 第六段车开走的距离（车坐标里车相对机位前移）
s6=np.arange(5230,N); dist=np.zeros(N); dist[s6]=np.cumsum(CARV[s6])*FD/FN
anch={}
for af in (W+"/render_full/_anchors.jsonl",W+"/render_full/_anchors2.jsonl"):
  if os.path.exists(af):
    for l in open(af):
        try: r=json.loads(l); anch[r["f"]-1]=r
        except Exception: pass
# 轨道锚点修正：取轨道几何中心（按键覆盖）
af=W+"/render_full/_anchors3.jsonl"
if os.path.exists(af):
    for l in open(af):
        try: r=json.loads(l); anch.setdefault(r["f"]-1,{}).update(r)
        except Exception: pass
def segof(f):
    for i in range(6):
        if SEGB[i]<=f<SEGB[i+1]: return i
    return 5
# ---------- 静态底图 ----------
def title_bar():
    im=Image.new("RGB",(Wd,TOP),(14,14,16)); d=ImageDraw.Draw(im)
    d.text((Wd//2,32),"影史留名的《人类之子》车内伏击长镜头，怎么拍出来的？",font=F(32),fill=(240,240,240),anchor="mm")
    d.text((Wd//2,73),"AI 还原阿方索·卡隆拍摄现场",font=F(23,False),fill=(226,184,92),anchor="mm")
    return im
TITLE=title_bar()
def tag(img,d,x,y,t,fs=20,pad=8,alpha=170,fill=(0,0,0),fg=(255,255,255)):
    f=F(fs); bb=d.textbbox((0,0),t,font=f); w=bb[2]-bb[0]+2*pad; h=bb[3]-bb[1]+2*pad-2
    ov=Image.new("RGBA",(w,h),fill+(alpha,)); img.paste(ov,(x,y),ov); d.text((x+pad,y+pad-bb[1]-1),t,font=f,fill=fg); return w,h
# ---------- 车内俯视小窗 ----------
MW=156; MAPH=320; SC=25.0; MCX=MW/2; MCY=Y3+40+MAPH/2-10
def m2p(x,y): return (MCX+x*SC, MCY-y*SC)
def minimap(img,f,si,trail=True):
    ov=Image.new("RGBA",(MW,SH),(8,8,10,215)); img.paste(ov,(0,Y3),ov); d=ImageDraw.Draw(img,"RGBA")
    d.text((MW//2,Y3+18),"机位 · 车内俯视",font=F(15),fill=(230,230,230),anchor="mm")
    dy=dist[f] if si==5 else 0.0
    # 车（第六段开走时向上移出）
    x0,y0=m2p(-0.94,2.0+dy); x1,y1=m2p(0.94,-2.0+dy)
    if y1>Y3+34:
        d.rounded_rectangle([x0,max(y0,Y3+34),x1,y1],radius=10,outline=(170,170,170),width=2)
        for yy in (0.32,-0.72):
            for xx in (-0.47,0,0.47):
                if yy>0 and xx==0: continue
                a=m2p(xx-0.2,yy+0.22+dy); b=m2p(xx+0.2,yy-0.22+dy)
                if a[1]>Y3+34: d.rectangle([a[0],a[1],b[0],b[1]],outline=(90,110,140),width=1)
        if y0>Y3+34: d.text(((x0+x1)/2,y0+3),"车头",font=F(11,False),fill=(160,160,160),anchor="mt")
    # 轨迹（本段，最近 3 秒）
    a=max(SEGB[si],f-72)
    pts=[m2p(CX[i],CY[i]) for i in range(a,f+1,3)]
    if len(pts)>1: d.line(pts,fill=SEGC[si]+(255,),width=2)
    px,py=m2p(CX[f],CY[f]); ang=math.radians(CYAW[f]); hf=math.radians(34); L=64
    dirv=lambda a_:(px+L*math.sin(a_),py-L*math.cos(a_))
    d.polygon([(px,py),dirv(ang-hf),dirv(ang+hf)],fill=SEGC[si]+(85,),outline=SEGC[si]+(230,))
    d.ellipse([px-6,py-6,px+6,py+6],fill=SEGC[si]+(255,),outline=(255,255,255,255),width=2)
    # 6 段时间条
    tl0,tl1=Y3+MAPH+50,Y3+SH-18
    d.text((MW//2,tl0-20),"6 段素材",font=F(15),fill=(230,230,230),anchor="mm")
    yy=tl0; tot=N
    for i in range(6):
        h=(tl1-tl0)*(SEGB[i+1]-SEGB[i])/tot
        col=SEGC[i] if i<=si else tuple(int(c*0.45) for c in SEGC[i])
        d.rectangle([16,yy,34,yy+h-3],fill=col)
        d.text((42,yy+h/2),SEGN[i],font=F(14),fill=(240,240,240) if i==si else (150,150,150),anchor="lm")
        if i==si:
            pos=yy+h*(f-SEGB[i])/(SEGB[i+1]-SEGB[i]); d.polygon([(6,pos-6),(6,pos+6),(14,pos)],fill=(255,255,255))
        yy+=h
    return d
# ---------- 说明文字 ----------
ORD=[]
for a,b,ks in SCHED:
    o_={}
    for k in ks:
        ys=[anch[x][k][1] for x in range(a,b+1) if x in anch and k in anch[x]]
        if ys: o_[k]=sum(ys)/len(ys)
    ORD.append(o_)
def labels(img,f):
    act=[]; wi=None
    for i_,(a,b,ks) in enumerate(SCHED):
        if a<=f<=b:
            al=min(1.0,(f-a)/7.0,(b-f)/7.0); act=[(k,al) for k in ks]; wi=i_
    if not act or f not in anch: return
    r=anch[f]; items=[]
    for k,al in act:
        if k not in r or r[k][2]<=0: continue
        x,y=r[k][0],r[k][1]
        if not (0<x<Wd and 0<y<SH): continue
        items.append((k,x,y,al))
    items=sorted(items,key=lambda t:ORD[wi].get(t[0],t[2]))  # 每组标签上下顺序固定，避免长时间显示时跳位
    ov=Image.new("RGBA",(Wd,SH),(0,0,0,0)); d=ImageDraw.Draw(ov); f17=F(17,False)
    lasty=150
    for k,x,y,al in items:
        ly=max(y-14,lasty+32,165); ly=min(ly,SH-34-32*(len(items)-1-items.index((k,x,y,al)))); lasty=ly
        t=LAB[k]; bb=d.textbbox((0,0),t,font=f17); w=bb[2]-bb[0]
        bx0=Wd-16-w-14; a_=int(255*al)
        d.line([(x,y),(bx0,ly+13)],fill=(255,255,255,int(170*al)),width=1)
        d.ellipse([x-3,y-3,x+3,y+3],fill=(255,255,255,a_))
        d.rectangle([bx0,ly,bx0+w+14,ly+26],fill=(0,0,0,int(120*al)))
        d.text((bx0+7,ly+13),t,font=f17,fill=(240,240,240,a_),anchor="lm")
    img.paste(ov,(0,Y3),ov)
# ---------- 一帧 ----------
def compose(f,orig,ren,freeze=None):
    si=segof(f); img=Image.new("RGB",(Wd,H),(14,14,16)); img.paste(TITLE,(0,0))
    o=orig.resize((Wd,OH),Image.BILINEAR)
    if freeze is not None: o=ImageEnhance.Brightness(o).enhance(0.85)
    img.paste(o,(0,TOP)); img.paste(ren,(0,Y3))
    d=ImageDraw.Draw(img)
    if freeze is None: labels(img,f)
    d=minimap(img,f,si)
    d=ImageDraw.Draw(img)
    tag(img,d,14,TOP+12,"原片" if freeze is None else "原片 · 定格在剪辑点")
    tag(img,d,MW+10,Y3+12,"拍摄现场")
    f20=F(21)
    if freeze is None:
        ty=Y3+12; f20=F(21); segt=SEGN[si]+"素材"
        w1=d.textbbox((0,0),segt,font=f20)[2]+20
        d.rectangle([Wd-14-w1,ty,Wd-14,ty+36],fill=SEGC[si]); d.text((Wd-14-w1/2,ty+18),segt,font=f20,fill=(10,10,10),anchor="mm")
        lines=EQ[si]+[shot(f)+(" · Arri 235" if si<5 else "")]
        yy=ty+42
        for j,t in enumerate(lines):
            fnt=F(18,False) if j==len(lines)-1 else F(18)
            bb=d.textbbox((0,0),t,font=fnt); ov=Image.new("RGBA",(bb[2]+16,28),(0,0,0,160)); img.paste(ov,(Wd-14-bb[2]-16,yy),ov)
            d.text((Wd-22,yy+14),t,font=fnt,fill=(255,255,255) if j<len(lines)-1 else (225,225,225),anchor="rm"); yy+=31
        # 字幕条
        cy0=H-CAP; d.rectangle([0,cy0,Wd,H],fill=(10,10,12)); d.rectangle([0,cy0,8,H],fill=SEGC[si])
        title,plot,cam=CAPS[si]
        d.text((28,cy0+14),"%s  %s – %s  %s"%(SEGN[si],tc(SEGB[si]),tc(SEGB[si+1]-1),title),font=F(26),fill=SEGC[si])
        d.text((28,cy0+56),"剧情："+plot,font=F(21,False),fill=(235,235,235))
        d.text((28,cy0+94),"镜头："+cam,font=F(21,False),fill=(235,235,235))
    else:
        k,(sf,why,src,fb,fa),ib,ia=freeze; c0,c1=SEGC[k],SEGC[k+1]
        d.rectangle([3,TOP+3,Wd-4,TOP+OH-4],outline=c1,width=6)
        d.text((Wd-20,TOP+22),"定格 2.5 秒",font=F(20),fill=(255,255,255),anchor="ra")
        cy=TOP+70
        d.text((Wd//2,cy+50),"第%s个剪辑点"%CN[k],font=F(50),fill=(255,255,255),anchor="mm",stroke_width=4,stroke_fill=(0,0,0))
        d.text((Wd//2,cy+118),why,font=F(27),fill=c1,anchor="mm",stroke_width=4,stroke_fill=(0,0,0))
        iw,ih=156,83; iy=TOP+58; gap=26
        for j,(th,lab,col) in enumerate([(ib,INSET_NOTE[k],c0),(ia,INSET_NOTE2[k],c1)]):
            ix=Wd-20-2*iw-gap+j*(iw+gap)
            img.paste(th.resize((iw,ih),Image.BILINEAR),(ix,iy)); d.rectangle([ix-2,iy-2,ix+iw+2,iy+ih+2],outline=col,width=3)
            d.text((ix+iw//2,iy+ih+16),lab,font=F(15),fill=(255,255,255),anchor="mm",stroke_width=3,stroke_fill=(0,0,0))
        d.text((Wd-20-iw-gap//2,iy+ih//2),"→",font=F(22),fill=(255,255,255),anchor="mm",stroke_width=3,stroke_fill=(0,0,0))
        ty=Y3+12; x=Wd-470
        d.rectangle([x,ty,x+140,ty+40],fill=c0); d.text((x+70,ty+20),SEGN[k],font=f20,fill=(10,10,10),anchor="mm")
        d.text((x+160,ty+20),"→",font=f20,fill=(255,255,255),anchor="mm")
        d.rectangle([x+180,ty,x+320,ty+40],fill=c1); d.text((x+250,ty+20),SEGN[k+1],font=f20,fill=(10,10,10),anchor="mm")
        ov=Image.new("RGBA",(132,40),(0,0,0,175)); img.paste(ov,(x+320,ty),ov); d.text((x+330,ty+20),"素材切换",font=f20,fill=(255,255,255),anchor="lm")
        t2="从这里接上另一次拍摄的素材"; bb=d.textbbox((0,0),t2,font=F(18,False))
        ov=Image.new("RGBA",(bb[2]+16,30),(0,0,0,175)); img.paste(ov,(Wd-14-bb[2]-16,ty+48),ov); d.text((Wd-22,ty+63),t2,font=F(18,False),fill=(235,235,235),anchor="rm")
        # 3D 区机位标记
        if f in anch and "head" in anch[f] and k<4:
            hx,hy=anch[f]["head"][0],anch[f]["head"][1]+Y3
            d.ellipse([hx-22,hy-22,hx+22,hy+22],outline=(255,255,255),width=3); d.line([hx-12,hy-12,hx+12,hy+12],fill=(255,255,255),width=3); d.line([hx-12,hy+12,hx+12,hy-12],fill=(255,255,255),width=3)
        # 时间条接缝线
        tl0,tl1=Y3+MAPH+50,Y3+SH-18; by=tl0+(tl1-tl0)*SEGB[k+1]/N
        d.rectangle([4,by-3,150,by+3],fill=(255,255,255)); d.text((150,by-6),"剪辑点%d"%(k+1),font=F(13),fill=(255,255,255),anchor="rb")
        cy0=H-CAP; d.rectangle([0,cy0,Wd,H],fill=(10,10,12)); d.rectangle([0,cy0,4,H],fill=c0); d.rectangle([4,cy0,8,H],fill=c1)
        d.text((28,cy0+26),"第%s个剪辑点 · %s → %s · %s"%(CN[k],SEGN[k],SEGN[k+1],HOWN[k]),font=F(26),fill=(255,255,255))
        d.text((28,cy0+80),"资料依据："+src,font=F(21,False),fill=(226,184,92))
    return img
# ---------- 主循环 ----------
def run():
    p=subprocess.Popen([FFM,"-v","error","-i",W+"/clip_2610_3030.mkv","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    fr_bytes=1024*544*3
    for _ in range(OFF+FA): p.stdout.read(fr_bytes)
    enc=subprocess.Popen([FFM,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(Wd,H),"-r","24000/1001","-i","-",
                          "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",OUTMP4],stdin=subprocess.PIPE)
    seamk={s[0]:i for i,s in enumerate(SEAMS)}
    insets={}
    def take_frame(tf_):  # 单独解码某帧（插图用）
        t=(tf_+OFF)*FD/FN
        q=subprocess.run([FFM,"-v","error","-ss","%.4f"%max(0,t-0.5),"-i",W+"/clip_2610_3030.mkv","-ss","0.5","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        return Image.frombytes("RGB",(1024,544),q[:fr_bytes])
    for f in range(FA,FB):
        buf=p.stdout.read(fr_bytes)
        if len(buf)<fr_bytes: break
        orig=Image.frombytes("RGB",(1024,544),buf)
        rp=W+"/render_full/%05d.jpg"%(f+1)
        ren=Image.open(rp).convert("RGB") if os.path.exists(rp) else Image.new("RGB",(1080,630),(40,40,40))
        if f in seamk:
            k=seamk[f]; s=SEAMS[k]
            ib=take_frame(s[3]); ia=take_frame(s[4])
            fz=compose(f,orig,ren,freeze=(k,s,ib,ia)).tobytes()
            for _ in range(FREEZE): enc.stdin.write(fz)
        enc.stdin.write(compose(f,orig,ren).tobytes())
        if f%200==0: print("f",f,flush=True)
    enc.stdin.close(); enc.wait(); p.kill()
    print("DONE",flush=True)
def mux_audio(video,final):
    pts=[0]+[sf for sf,*_ in SEAMS]+[N]; fl=[];  ins=[]
    for i in range(len(pts)-1):
        a=(pts[i]+OFF)*FD/FN; b=(pts[i+1]+OFF)*FD/FN
        fl.append("[0:a]atrim=%.4f:%.4f,asetpts=PTS-STARTPTS[a%d]"%(a,b,i)); ins.append("[a%d]"%i)
        if i<len(pts)-2:
            fl.append("anullsrc=r=48000:cl=stereo,atrim=0:%.4f[s%d]"%(FREEZE*1001/24000,i)); ins.append("[s%d]"%i)
    fl.append("%sconcat=n=%d:v=0:a=1[aout]"%("".join(ins),len(ins)))
    af=W+"/_audio_full.m4a"
    subprocess.run([FFM,"-v","error","-y","-i",W+"/clip_2610_3030.mkv","-filter_complex",";".join(fl),"-map","[aout]","-ac","2","-ar","48000","-c:a","aac","-b:a","192k",af],check=True)
    subprocess.run([FFM,"-v","error","-y","-i",video,"-i",af,"-map","0:v","-map","1:a","-c:v","copy","-c:a","copy","-shortest","-dn","-map_metadata","-1","-map_chapters","-1","-movflags","+faststart",final],check=True)
    print("MUXED",final,flush=True)
def grab(tf_):
    t=(tf_+OFF)*FD/FN
    q=subprocess.run([FFM,"-v","error","-ss","%.4f"%max(0,t-0.5),"-i",W+"/clip_2610_3030.mkv","-ss","0.5","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return Image.frombytes("RGB",(1024,544),q[:1024*544*3])
def stills(frames,rdir,outdir):
    global anch
    af=rdir+"/_anchors.jsonl"
    for l in open(af):
        r=json.loads(l); anch[r["f"]-1]=r
    os.makedirs(outdir,exist_ok=True)
    for f in frames:
        ren=Image.open(rdir+"/%05d.jpg"%(f+1)).convert("RGB")
        compose(f,grab(f),ren).save(outdir+"/still_%05d.jpg"%f,quality=90)
    print("STILLS",flush=True)
if __name__=="__main__":
    if len(sys.argv)>5 and sys.argv[5]=="mux": mux_audio(OUTMP4,sys.argv[6])
    elif sys.argv[2]=="stills": stills([int(x) for x in sys.argv[3].split(",")],sys.argv[4],sys.argv[5] if False else sys.argv[4]+"/stills")
    else: run()

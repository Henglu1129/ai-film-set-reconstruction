"""Four-panel layouts and rational freeze timing. See references/hidden-cut-layout.md.
The timeline uses the standard library. Pillow is optional for panel and cut-card rendering.
"""
import argparse
import csv
from fractions import Fraction as Q
import json
import sys

# Edges in final, square-pixel output. Coordinates are x, y, width, height.
LAYOUTS = {
    'portrait': dict(size=(1620,2700), film=(26,184,1568,882), stage=(26,1144,1568,882),
                     route=(26,2096,776,582), top=(818,2096,776,582)),
    'wide': dict(size=(2560,1440), film=(24,74,1248,702), stage=(1288,74,1248,702),
                 route=(24,824,800,600), top=(840,824,1696,600)),
}


def timeline(frames, cuts=(), fps='24', seconds='3', hold_fps='24', audio_rate=48000, pts=None):
    """Yield output frames. Cuts are source frames shown first on the card, then once in motion.
    For VFR provide N+1 rational timestamps in seconds, including the source end boundary.
    Audio samples are per channel, half-open. Seek by out_s <= time < end_s.
    """
    cuts = list(cuts)
    rate, hrate, length = map(Q, (fps, hold_fps, seconds))
    if not isinstance(frames, int) or frames < 1 or min(rate, hrate, audio_rate) <= 0 or length < 0:
        raise ValueError("Invalid frame count, rate or hold duration")
    if cuts != sorted(set(cuts)) or any(type(f) is not int or not 0 < f < frames for f in cuts):
        raise ValueError("Cuts must be distinct ascending interior source-frame numbers")
    if pts is not None:
        pts = list(map(Q, pts))
        if len(pts) != frames + 1 or any(a >= b for a,b in zip(pts,pts[1:])):
            raise ValueError("Expected N+1 strictly increasing time boundaries")
    count = round(hrate*length)
    if length and not count and cuts:
        raise ValueError("Hold too short for the requested display rate")
    # For noninteger length*rate use equal subdivisions so the total duration stays exact.
    n = take = 0
    for f in range(frames):
        t = Q(f)/rate if pts is None else pts[f]-pts[0]
        dt = 1/rate if pts is None else pts[f+1]-pts[f]
        freeze = take < len(cuts) and cuts[take] == f
        t0 = t + take*length
        if freeze:
            take += 1
        for j in range(count if freeze else 0):
            a, b = t0+length*j/count, t0+length*(j+1)/count
            yield dict(n=n, f=f, kind='hold', shot=take+1, cut=take, source_s=t,
                       out_s=a, end_s=b, sample0=round(a*audio_rate), sample1=round(b*audio_rate))
            n += 1
        a, b = t+take*length, t+take*length+dt
        yield dict(n=n, f=f, kind='play', shot=take+1, cut=0, source_s=t,
                   out_s=a, end_s=b, sample0=round(a*audio_rate), sample1=round(b*audio_rate))
        n += 1


def _fit(pic, size, strict=False):
    from PIL import Image, ImageOps
    if strict and abs(pic.width*size[1]/(pic.height*size[0])-1) > .005:
        raise ValueError("Reframe the teaching camera for %s instead of stretching or cropping" % (size,))
    return ImageOps.pad(pic.convert('RGB'), size, method=Image.Resampling.LANCZOS, color='#0c1216')


def panels(layout, film, stage, route, top, *, card=None, background=None, strict=True):
    """Pass four same-f images and optional project title/background. Use caption_panels afterwards or add custom titles."""
    from PIL import Image
    grid = LAYOUTS[layout]
    canvas = background.copy().convert('RGB') if background is not None else Image.new('RGB',grid['size'],'#0c1216')
    if canvas.size != grid['size']:
        raise ValueError("Unexpected background size")
    for name, pic in [('film',film),('stage',card if card is not None else stage),('route',route),('top',top)]:
        x,y,w,h = grid[name]
        canvas.paste(_fit(pic,(w,h),strict and name!='film'),(x,y))
    return canvas


def cut_card(layout, title, reason, pair, methods, font_path, *, labels=('剪辑前','剪辑后'),
             colors=('#ff904b','#32dfeb'), note='画面定位示意，合成可能跨越多帧', font_index=0):
    """Make the stage-only card. Pass localized copy and a font covering every glyph."""
    from PIL import Image, ImageDraw, ImageFont
    w,h = LAYOUTS[layout]['stage'][2:]
    im = Image.new('RGB',(w,h),'#171e22')
    d = ImageDraw.Draw(im)
    white = '#fff8e8'
    def line(x,y,s,sz,width,color=white):
        for n in range(round(sz*w),round(sz*w*.76)-1,-1):
            font = ImageFont.truetype(str(font_path),n,index=font_index)
            if '\n' not in s and d.textlength(s,font=font) <= width*w:
                d.text((round(w*x),round(h*y)),s,font=font,fill=color,anchor='mm')
                return
        raise ValueError("Shorten card text: "+s)
    line(.5,.096,title,.039,.94,'#ffd56e')
    line(.5,.205,reason,.033,.94)
    for k in range(2):
        x = round((.03+.52*k)*w)
        y = round(.29*h)
        sw,sh = round(.42*w),round(.42*h)
        im.paste(_fit(pair[k], (sw,sh)),(x,y))
        d.rectangle((k*w//2,0,(k+1)*w//2-1,round(.005*w)),fill=colors[k])
        d.rectangle((x,y+sh,x+sw-1,y+sh+round(.004*w)),fill=colors[k])
        line(.24+.52*k,.775,labels[k],.022,.43,'#c3cbce')
        line(.24+.52*k,.855,methods[k],.035,.44,colors[k])
    cx,cy=w//2,h//2
    r=round(.027*w)
    d.line((cx-r,cy,cx+r,cy),fill=white,width=5)
    d.line([(cx+r//2,cy-r//2),(cx+r,cy),(cx+r//2,cy+r//2)],fill=white,width=5)
    if note:
        line(.5,.951,note,.019,.94,'#c3cbce')
    return im


def caption_panels(canvas, layout, row, title, methods, colors, bounds, font_path, *,
                   lang='zh', font_index=0, route_hint='', top_hint=''):
    """Label an RGB composite in place. Bounds are source seconds [0, cut1, ..., end].
    Keep title, method names and hints in the chosen language. Pass each row from timeline().
    """
    from PIL import ImageDraw, ImageFont
    grid = LAYOUTS[layout]
    edges = list(map(Q, bounds))
    i, t = int(row['shot'])-1, Q(row['source_s'])
    hold = row['kind'] == 'hold'
    if (lang not in ('zh','en') or canvas.size != grid['size'] or canvas.mode != 'RGB'
            or len(edges) != len(methods)+1 or len(methods) != len(colors)
            or not 0 <= i < len(methods) or edges[0] != 0
            or any(b <= a for a,b in zip(edges,edges[1:])) or not edges[i] <= t < edges[i+1]
            or (hold and (not i or t != edges[i]))):
        raise ValueError("Check language, RGB canvas, shot number and source boundaries")
    en = lang == 'en'
    names = (('ORIGINAL FILM','AI-ASSISTED 3D RECONSTRUCTION','CAMERA PATH','OVERHEAD BLOCKING') if en
             else ('电影原片','AI 基于原片建模 3D 片场','全局路线图','俯视调度'))
    if hold:
        status = f'SHOT {i:02}   →   SHOT {i+1:02}' if en else f'第 {i} 条素材   →   第 {i+1} 条素材'
    else:
        status = (f'SHOT {i+1:02} / {len(methods):02}   |   ' if en else f'第 {i+1} 条素材 · ') + methods[i]
    d = ImageDraw.Draw(canvas)
    white, gold = '#fff8e8', '#ffdb82'
    def tag(x, y, text, size, width, color=white, anchor='lm', box=False):
        if not text:
            return
        for n in range(size, round(size*.76)-1, -1):
            font = ImageFont.truetype(str(font_path),n,index=font_index)
            chunks = text.split('→')
            lengths = [d.textlength(chunk,font=font) for chunk in chunks]
            total = sum(lengths) + (len(chunks)-1)*n
            if total <= width and '\n' not in text:
                if len(chunks) > 1:
                    # Draw transition and route arrows even when a Latin font lacks U+2192.
                    pen = x - total if anchor == 'rm' else x - total/2 if anchor == 'mm' else x
                    for j, (chunk, length) in enumerate(zip(chunks, lengths)):
                        if j:
                            left, right, tip = round(pen+n*.08), round(pen+n*.92), round(.21*n)
                            stroke = max(2,round(n*.08))
                            d.line((left,y,right,y),fill=color,width=stroke)
                            d.line([(right-tip,y-tip),(right,y),(right-tip,y+tip)],fill=color,width=stroke)
                            pen += n
                        d.text((round(pen),y),chunk,font=font,anchor='lm',fill=color)
                        pen += length
                    return
                if box:
                    a,b,c,e = d.textbbox((x,y),text,font=font,anchor=anchor)
                    d.rectangle((a-16,b-10,c+16,e+10),fill='#101617')
                    d.rectangle((a-16,b-10,a-12,e+10),fill=colors[i])
                d.text((x,y),text,font=font,anchor=anchor,fill=color)
                return
        raise ValueError("Shorten label: " + text)

    portrait = layout == 'portrait'
    if portrait:
        tag(810,48,title,52,1568,anchor='mm')
        tag(26,149,names[0],38,1568)
        tag(26,1108,names[1],38,770)
        tag(1594,1108,status,37,780,gold if hold else colors[i],'rm')
        y, bottom = 101, 2062
    else:
        tag(24,33,title,43,1750)
        tag(2536,33,status,34,730,gold if hold else colors[i],'rm')
        for index,x in enumerate((42,1306)):
            if not (index and hold):
                tag(x+16,114,names[index],26,1180,box=True)
        y, bottom = 65, 800
    for j,(key,hint) in enumerate((('route',route_hint),('top',top_hint))):
        x,_,w,_ = grid[key]
        size = 33 if portrait else 27
        used = 330 if en else 175
        tag(x,bottom,names[j+2],size,used)
        tag(x+w,bottom,hint,size-2,w-used-18,gold if j else colors[i],'rm')
    x = grid['film'][0]
    span = canvas.width - 2*x
    def px(sec):
        return x + round(span*sec/edges[-1])
    for k,(a,b) in enumerate(zip(edges,edges[1:])):
        end = max(px(a), px(b)-4)
        d.line((px(a),y,end,y),fill='#445053',width=4)
        if t >= a:
            d.line((px(a),y,min(px(t),end),y),fill=colors[k],width=4)
    head = px(t)
    d.ellipse((head-5,y-5,head+5,y+5),fill=white)
    return canvas


def self_test():
    for grid in LAYOUTS.values():
        w,h=grid['size']
        boxes=[]
        for name in ('film','stage','route','top'):
            x,y,u,v=grid[name]
            assert 0 <= x < x+u <= w and 0 <= y < y+v <= h
            assert all(x+u<=a or y+v<=b or a+c<=x or b+d<=y for a,b,c,d in boxes)
            boxes.append(grid[name])
    v=list(timeline(7,[1,5],'24000/1001'))
    assert [r['f'] for r in v if r['kind']=='play']==list(range(7))
    assert v[73]['f']==1 and v[77]['f']==5 and v[77]['cut']==2
    assert v[73]['sample0']-v[1]['sample0']==144000
    assert all(a['end_s']==b['out_s'] and a['sample1']==b['sample0'] for a,b in zip(v,v[1:]))
    v=list(timeline(3,[2],pts=['10','10.1','10.3','10.34'],seconds='2.5',hold_fps='25'))
    assert v[-1]['end_s']==Q('2.84') and v[-1]['out_s']==Q('2.8')
    assert len(list(timeline(20,[])))==20 and len(list(timeline(20,[3],seconds=0)))==20
    print('longtake_delivery OK')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--self-test',action='store_true')
    p.add_argument('--layout',choices=list(LAYOUTS))
    p.add_argument('--frames',type=int)
    p.add_argument('--cuts',type=int,nargs='*',default=[])
    p.add_argument('--fps',default='24')
    p.add_argument('--seconds',default='3')
    p.add_argument('--hold-fps',default='24')
    p.add_argument('--audio-rate',type=int,default=48000)
    p.add_argument('--pts',help='N+1 time boundaries in seconds, one rational value per line')
    a=p.parse_args()
    if a.self_test:
        self_test()
    elif a.layout:
        print(json.dumps(LAYOUTS[a.layout]))
    elif a.frames is not None:
        pts=None
        if a.pts:
            with open(a.pts,encoding='utf-8-sig') as fp:
                pts=[line.strip() for line in fp if line.strip()]
        for row in timeline(a.frames,a.cuts,a.fps,a.seconds,a.hold_fps,a.audio_rate,pts):
            if row['n']==0:
                writer=csv.DictWriter(sys.stdout,fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
    else:
        p.error('Choose --frames N, --layout or --self-test')

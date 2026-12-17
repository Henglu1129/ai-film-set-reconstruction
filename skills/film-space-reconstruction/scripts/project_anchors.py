"""Blender background script. Compare 3D landmarks with measured image points."""
import argparse, csv, math, statistics, sys
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def project(scene, row, width, height):
    cam = scene.camera
    if not cam or cam.type != "CAMERA" or cam.data.type != 'PERSP':
        raise ValueError("A perspective camera is required")
    if row.get('camera') and cam.name != row['camera']:
        raise ValueError("Unexpected active camera at frame " + row['frame'])
    r = scene.render
    aspect = r.resolution_x*r.pixel_aspect_x/(r.resolution_y*r.pixel_aspect_y)
    if r.use_border or abs(aspect*height-width)>1.01:
        raise ValueError("Disable render border and match active image aspect ratio")
    x,y,z,u,v = [float(row[k]) for k in ('x','y','z','u','v')]
    if not all(map(math.isfinite,(x,y,z,u,v))) or not (0<=u<=width and 0<=v<=height):
        raise ValueError("Invalid coordinates")
    p = world_to_camera_view(scene,cam,Vector((x,y,z)))
    if p.z<=0:
        return [cam.name, 'behind','','','','','']
    a,b = p.x*width,(1-p.y)*height
    status = 'ok'
    if not cam.data.clip_start <= p.z <= cam.data.clip_end:
        status='clipped'
    elif not (0<=a<=width and 0<=b<=height):
        status='outside'
    return [cam.name,status,*[round(t,3) for t in (a,b,a-u,b-v,math.hypot(a-u,b-v))]]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('csv_in',type=Path)
    ap.add_argument('csv_out',type=Path)
    ap.add_argument('--size',nargs=2,type=int,required=True)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    if min(args.size)<1: ap.error("width and height must be positive")
    with args.csv_in.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if not rows: ap.error("empty input")
    scene=bpy.context.scene
    old=scene.frame_current
    output=[]
    try:
        for row in rows:
            frame=int(row['frame'])
            scene.frame_set(frame)
            bpy.context.view_layer.update()
            output.append([frame,row['id'],row.get('set') or 'fit',*project(scene,row,*args.size)])
    finally:
        scene.frame_set(old)
    with args.csv_out.open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow('frame id set camera status projected_u projected_v dx dy distance_px'.split())
        w.writerows(output)
    for frame,label in sorted({(r[0],r[2]) for r in output}):
        same=[r for r in output if r[0]==frame and r[2]==label]
        errors=[r[-1] for r in same if r[4]=='ok']
        print('frame',frame,label,'in frustum',len(errors),'of',len(same),'median/max px',
              (round(statistics.median(errors),3),max(errors)) if errors else 'n/a')
if __name__=='__main__': main()

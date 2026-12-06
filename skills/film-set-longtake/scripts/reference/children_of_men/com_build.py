# 《人类之子》车内长镜头 · Blender 搭建（脚本化，可重跑）。场景名 COM；Blender 帧号 = take 帧号 + 1
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
W="/Users/<you>/Downloads/电影拍摄还原/人类之子/work"
SCRIPTS=W+"/scripts"
if SCRIPTS not in sys.path: sys.path.append(SCRIPTS)
TR=None
FN,FD=27021,1127; OFF=118; N=5941
SEGC=[(0.965,0.79,0.055),(0.925,0.384,0.627),(0.25,0.784,0.878),(0.47,0.81,0.376),(0.957,0.55,0.204),(0.627,0.47,0.94)]
def tf(s):
    m,x=s.split(':'); return (int(m)*60+float(x)-1570)*FN/FD-OFF
def F(s): return int(round(tf(s)))+1   # Blender frame
def load_traj():
    global TR; TR=json.load(open(W+"/cfg/traj_v3.json")); return TR
# ---------------- 基础 ----------------
def scene():
    sc=bpy.data.scenes.get("COM")
    if not sc:
        sc=bpy.data.scenes.new("COM")
    sc.render.fps=24; sc.render.fps_base=1.001; sc.frame_start=1; sc.frame_end=N
    sc.render.resolution_x=1080; sc.render.resolution_y=630; sc.render.resolution_percentage=100
    try: sc.render.engine="BLENDER_EEVEE"
    except Exception: sc.render.engine="BLENDER_EEVEE_NEXT"
    sc.unit_settings.system="METRIC"
    return sc
def coll(name,parent=None):
    sc=scene(); c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name); (parent or sc.collection).children.link(c)
    return c
def clear_coll(name):
    c=bpy.data.collections.get(name)
    if not c: return
    for o in list(c.all_objects): bpy.data.objects.remove(o,do_unlink=True)
def mat(name,rgb,rough=0.7,alpha=1.0,emit=None,metal=0.0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=(*rgb,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        try: m.surface_render_method="BLENDED"
        except Exception: m.blend_method="BLEND"
    if emit:
        b.inputs["Emission Color"].default_value=(*emit[:3],1); b.inputs["Emission Strength"].default_value=emit[3]
    return m
def cmat(rgb,**k): return mat("c_%03d_%03d_%03d"%tuple(int(v*255) for v in rgb)+("_a%02d"%int(k.get('alpha',1)*99) if k.get('alpha',1)<1 else "")+("_e" if k.get('emit') else ""),rgb,**k)
_RIGCOL=None
def _pcol(parent,col):
    if col: return col
    if _RIGCOL is not None: return _RIGCOL
    if parent and parent.users_collection: return parent.users_collection[0]
    return coll("COM_MISC")
def box(name,c,sx,sy,sz,m,parent=None,rot=(0,0,0),col=None):
    col=_pcol(parent,col)
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=c; o.scale=(sx,sy,sz); o.rotation_euler=rot
    o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def cyl(name,a,b,r,m,parent=None,verts=12,col=None):
    col=_pcol(parent,col)
    a=Vector(a); b=Vector(b); d=b-a
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=verts,radius1=r,radius2=r,depth=d.length); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=(a+b)/2
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def dup(src_name,name,col,parent=None,linked=True):
    s=bpy.data.objects[src_name]; o=s.copy()
    if not linked: o.data=s.data.copy()
    o.name=name; o.rotation_mode='XYZ'; o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,1,1); o.parent=None
    for k in list(o.keys()):
        if k=="com_norm": del o[k]
    col.objects.link(o)
    if parent: o.parent=parent
    return o
# 关键帧批量写入（Blender 5：分层动作 / channelbag）
def _fcurve(o,path,index):
    if o.animation_data is None: o.animation_data_create()
    ad=o.animation_data
    if ad.action is None:
        ad.action=bpy.data.actions.new(o.name+"_act")
    act=ad.action
    if ad.action_slot is None:
        slot=act.slots.new(id_type='OBJECT',name=o.name); ad.action_slot=slot
    from bpy_extras import anim_utils
    bag=anim_utils.action_ensure_channelbag_for_slot(act,ad.action_slot)
    fc=bag.fcurves.find(path,index=index)
    if fc: bag.fcurves.remove(fc)
    return bag.fcurves.new(path,index=index)
def keys(o,path,index,frames,vals,interp=1):
    fc=_fcurve(o,path,index); frames=np.asarray(frames,np.float32); vals=np.asarray(vals,np.float32); n=len(frames)
    fc.keyframe_points.add(n); co=np.empty(2*n,np.float32); co[0::2]=frames; co[1::2]=vals
    fc.keyframe_points.foreach_set("co",co); fc.keyframe_points.foreach_set("interpolation",np.full(n,interp,np.int32)); fc.update(); return fc
def vis_keys(o,ranges):
    """ranges: [(a,b)] Blender 帧范围内可见，其余隐藏"""
    ev={1:1.0}
    for a,b in ranges:
        ev[int(a)]=0.0; ev.setdefault(int(b)+1,1.0)
        if int(b)+1 in ev and ev[int(b)+1]!=0.0: ev[int(b)+1]=1.0
    fr=sorted(ev); vv=[ev[f] for f in fr]
    keys(o,"hide_render",0,fr,vv,interp=0); keys(o,"hide_viewport",0,fr,vv,interp=0)
# ---------------- 车 + 车内 ----------------
BELT=1.10; RAILZ=2.15
SEATS={"luke":(0.47,0.32),"julian":(-0.47,0.32),"theo":(-0.47,-0.72),"miriam":(0.0,-0.72),"kee":(0.47,-0.72)}
def build_car():
    c=coll("COM_CAR"); clear_coll("COM_CAR")
    car=bpy.data.objects.new("CAR",None); c.objects.link(car); car.empty_display_size=1.5
    body=dup("A_car_multipla","CAR_body",c,car,linked=False)
    me=body.data; me.transform(Matrix.Diagonal((0.85,1.0,0.9,1.0)))
    bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,BELT),plane_no=(0,0,1),clear_outer=True)
    bm.to_mesh(me); bm.free(); me.update()
    for p in me.polygons: p.use_smooth=True
    dark=cmat((0.035,0.04,0.045)); seatm=cmat((0.22,0.27,0.33)); dash=cmat((0.09,0.09,0.1))
    # 车内：地板、内侧门板、仪表台、方向盘
    box("CAR_floor",(0,-0.15,0.38),1.62,3.3,0.04,dark,car)
    for sx in (-1,1): box("CAR_doorpanel_%d"%sx,(sx*0.84,-0.2,0.75),0.05,3.0,0.7,dark,car)
    box("CAR_rearpanel",(0,-1.78,0.75),1.6,0.05,0.7,dark,car)
    box("CAR_dash",(0,1.1,0.88),1.62,0.45,0.22,dash,car)
    tor=bpy.data.meshes.new("CAR_wheel"); bm=bmesh.new()
    bmesh.ops.create_circle(bm,cap_ends=False,segments=24,radius=0.19); bm.to_mesh(tor); bm.free()
    w=bpy.data.objects.new("CAR_wheel",tor); c.objects.link(w); w.parent=car; w.location=(0.47,0.78,1.0); w.rotation_euler=(math.radians(62),0,0)
    sk=w.modifiers.new("sk","SKIN") if False else None
    wt=w.modifiers.new("t","WIREFRAME"); wt.thickness=0.03; w.data.materials.append(dash)
    # 座椅：坐垫 + 可放倒的靠背（靠背单独物体，原点在铰链）
    for nm,(x,y) in SEATS.items():
        box("SEAT_cush_"+nm,(x,y,0.55),0.48,0.5,0.14,seatm,car)
        hinge=bpy.data.objects.new("SEAT_hinge_"+nm,None); c.objects.link(hinge); hinge.parent=car; hinge.location=(x,y-0.26,0.6)
        b=box("SEAT_back_"+nm,(0,0,0.33),0.48,0.12,0.66,seatm,hinge); b.rotation_euler=(0,0,0)
        hinge.rotation_euler=(math.radians(-8),0,0)
    # 挡风玻璃（可翻开）：铰链在前端
    wh=bpy.data.objects.new("WS_hinge",None); c.objects.link(wh); wh.parent=car; wh.location=(0,1.38,BELT-0.02)
    ws=box("WS_glass",(0,-0.28,0.32),1.52,0.02,0.72,cmat((0.6,0.75,0.85),alpha=0.22,rough=0.05),wh); ws.rotation_euler=(math.radians(-38),0,0)
    return car
def build_rig():
    c=coll("COM_RIG"); clear_coll("COM_RIG"); car=bpy.data.objects["CAR"]
    global _RIGCOL; _RIGCOL=c
    white=cmat((0.85,0.85,0.85),rough=0.4); black=cmat((0.03,0.03,0.035),rough=0.35); alu=cmat((0.5,0.5,0.52),rough=0.3,metal=0.8)
    for i,(px,py) in enumerate([(-0.86,-1.45),(0.86,-1.45),(-0.86,1.2),(0.86,1.2)]):
        cyl("RIG_post_%d"%i,(px,py,BELT-0.05),(px,py,RAILZ),0.035,white,car)
    for sx in (-1,1): box("RIG_rail_%d"%sx,(sx*0.86,-0.15,RAILZ+0.03),0.07,3.5,0.08,black,car)
    cross=box("RIG_cross",(0,0,RAILZ+0.1),1.92,0.09,0.07,black,car)
    carr=box("RIG_carriage",(0,0,RAILZ+0.05),0.18,0.2,0.1,alu,car)
    pole=box("RIG_pole",(0,0,0),0.06,0.06,1.0,black,car)
    head_root=bpy.data.objects.new("RIG_head",None); c.objects.link(head_root); head_root.parent=car; head_root.rotation_mode='XYZ'
    h=dup("A_sparrow_head","RIG_head_mesh",c,head_root)
    s=0.55/0.62; h.scale=(s,s,s); h.location=(0,0.02,-0.12); h.rotation_euler=(0,0,math.pi)   # 镜头中心大约在网格底部上方 0.12m 处
    # 取景锥（每段一种颜色）
    for si in range(6):
        fr=frustum("RIG_frustum_%d"%si,head_root,c,SEGC[si],length=1.9)
    # 半透明操作舱 + 车顶平台 + 平台上的人
    cab=box("RIG_cabin",(0,-1.85,RAILZ+0.48),0.95,0.62,0.66,cmat((0.9,0.92,0.95),alpha=0.28,rough=0.15),car)
    box("RIG_ledge",(0,-2.25,RAILZ+0.12),2.1,1.0,0.06,cmat((0.42,0.42,0.44),rough=0.6),car)
    box("RIG_ledge_rail",(0,-2.72,RAILZ+0.55),2.1,0.03,0.03,white,car)
    for sy in (-1,1): cyl("RIG_pod_mount_%d"%sy,(0,sy*1.95,0.42),(0,sy*2.25,0.25),0.03,black,car)
    globals()["_RIGCOL"]=None
    fp=dup("A_driver_pod","RIG_pod_front",c,car); fp.location=(0,2.02+0.98,0.02)
    rp=dup("A_driver_pod","RIG_pod_rear",c,car); rp.location=(0,-2.0-0.98,0.02); rp.rotation_euler=(0,0,math.pi)
    return head_root
def frustum(name,parent,col,rgb,length=1.4,hfov=68,aspect=1024/544):
    t=math.tan(math.radians(hfov/2))*length; u=t/aspect
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    v0=bm.verts.new((0,0,0)); vs=[bm.verts.new((x,length,z)) for x,z in ((-t,-u),(t,-u),(t,u),(-t,u))]
    for i in range(4): bm.faces.new((v0,vs[i],vs[(i+1)%4]))
    bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.parent=parent
    o.data.materials.append(cmat(rgb,alpha=0.14,emit=(*rgb,0.5)))
    wf=o.copy(); wf.data=me; wf.name=name+"_wire"; col.objects.link(wf); wf.parent=parent
    m=wf.modifiers.new("w","WIREFRAME"); m.thickness=0.012; wf.data=me.copy(); wf.data.materials.clear(); wf.data.materials.append(cmat(rgb,emit=(*rgb,2.0)))
    return o
# ---------------- 动画：车、机位、吊杆 ----------------
def animate_car_and_rig(step=1):
    tr=TR or load_traj(); car=bpy.data.objects["CAR"]
    fr=np.arange(1,N+1,step,dtype=np.float32); idx=(fr-1).astype(int)
    cx=np.array(tr["car"]["x"])[idx]; cy=np.array(tr["car"]["y"])[idx]; cyaw=np.radians(np.array(tr["car"]["yaw"])[idx])
    keys(car,"location",0,fr,cx); keys(car,"location",1,fr,cy); keys(car,"location",2,fr,np.zeros_like(cx))
    car.rotation_mode='XYZ'; keys(car,"rotation_euler",2,fr,-cyaw)
    seg=np.array(tr["seg"]); C=tr["cam"]
    x=np.array(C["x"]); y=np.array(C["y"]); z=np.array(C["z"]); yaw=np.array(C["yaw"]); pit=np.array(C["pitch"])
    # S6 的摄影机不在车上：车上机头停在最后一个车内位置
    s6=seg==5; last=np.where(seg==4)[0][-1]
    hx,hy,hz,hyaw,hp=x.copy(),y.copy(),z.copy(),yaw.copy(),pit.copy()
    for arr in (hx,hy,hz,hyaw,hp): arr[s6]=arr[last]
    hx=np.clip(hx,-0.6,0.6); hy=np.clip(hy,-0.12,1.02)
    head=bpy.data.objects["RIG_head"]
    keys(head,"location",0,fr,hx[idx]); keys(head,"location",1,fr,hy[idx]); keys(head,"location",2,fr,hz[idx])
    keys(head,"rotation_euler",0,fr,np.radians(hp[idx])); keys(head,"rotation_euler",2,fr,-np.radians(hyaw[idx])); keys(head,"rotation_euler",1,fr,np.zeros(len(fr)))
    cross=bpy.data.objects["RIG_cross"]; keys(cross,"location",1,fr,hy[idx])
    carr=bpy.data.objects["RIG_carriage"]; keys(carr,"location",0,fr,hx[idx]); keys(carr,"location",1,fr,hy[idx])
    pole=bpy.data.objects["RIG_pole"]; top=RAILZ+0.02; bot=hz+0.42
    keys(pole,"location",0,fr,hx[idx]); keys(pole,"location",1,fr,hy[idx]); keys(pole,"location",2,fr,((top+bot)/2)[idx]); keys(pole,"scale",2,fr,(top-bot)[idx])
    # 取景锥按段显示（S6 车上机头不显示锥）
    segs=[(0,2067),(2067,3077),(3077,3540),(3540,4186),(4186,5230)]
    for si,(a,b) in enumerate(segs):
        for suf in ("","_wire"): vis_keys(bpy.data.objects["RIG_frustum_%d%s"%(si,suf)],[(a+1,b)])
    for suf in ("","_wire"): vis_keys(bpy.data.objects["RIG_frustum_5%s"%suf],[])
    return True
# 胶片机位相机（同机位对照用）
def film_cams():
    c=coll("COM_CAMS"); tr=TR or load_traj()
    for nm in ("CHK_FilmCam",):
        o=bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o,do_unlink=True)
    cd=bpy.data.cameras.new("CHK_FilmCam"); cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.angle=math.radians(68); cd.clip_start=0.03
    cam=bpy.data.objects.new("CHK_FilmCam",cd); c.objects.link(cam)
    # 车内段：挂在车上（父级 CAR）；S6：世界坐标，按车停住时的车坐标换算
    return cam
def _world_arrays():
    tr=TR or load_traj(); seg=np.array(tr["seg"]); C=tr["cam"]
    x=np.array(C["x"]); y=np.array(C["y"]); z=np.array(C["z"]); yaw=np.radians(C["yaw"]); pit=np.radians(C["pitch"])
    carx=np.array(tr["car"]["x"]); cary=np.array(tr["car"]["y"]); cyaw=np.radians(tr["car"]["yaw"])
    s6=seg==5; stop=np.where(seg==4)[0][-1]
    bx=carx.copy(); by=cary.copy(); byaw=cyaw.copy()
    bx[s6]=carx[stop]; by[s6]=cary[stop]; byaw[s6]=cyaw[stop]
    # 车坐标 -> 世界：yaw_car 0=+Y；车的右(+x)
    ca,sa=np.cos(byaw),np.sin(byaw)
    wx=bx+ca*x+sa*y; wy=by-sa*x+ca*y
    wyaw=yaw+byaw
    return seg,wx,wy,z,wyaw,pit,bx,by,byaw
def smooth(a,sig,seg):
    out=a.copy()
    for s in np.unique(seg):
        m=np.where(seg==s)[0]; v=a[m]; r=int(3*sig); k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); k/=k.sum()
        vp=np.pad(v,r,mode='edge'); out[m]=np.convolve(vp,k,mode='valid')
    return out
TOP_LENS=24; TOP_OFF=(-2.1,2.7,6.6); TOP_TGT=(0.1,-0.65,0.7); S6_OFF=(-5.8,-9.5,5.2); S6_TGT=(0.2,-0.8,0.4)
def animate_cams(step=1):
    seg,wx,wy,z,wyaw,pit,bx,by,byaw=_world_arrays()
    fr=np.arange(1,N+1,step,dtype=np.float32); idx=(fr-1).astype(int)
    cam=bpy.data.objects.get("CHK_FilmCam") or film_cams(); cam.rotation_mode='XYZ'
    keys(cam,"location",0,fr,wx[idx]); keys(cam,"location",1,fr,wy[idx]); keys(cam,"location",2,fr,z[idx])
    # Blender 相机看 -Z：先绕 X 转 90°+pitch，再绕 Z 转 -yaw
    keys(cam,"rotation_euler",0,fr,(np.pi/2+pit)[idx]); keys(cam,"rotation_euler",1,fr,np.zeros(len(fr))); keys(cam,"rotation_euler",2,fr,(-wyaw)[idx])
    # 全景 TopCam：始终斜上方俯视整辆车（跟着车走，不跟单个机位）；第六段改成路边固定全景
    c=coll("COM_CAMS"); top=bpy.data.objects.get("TopCam")
    if not top:
        td=bpy.data.cameras.new("TopCam"); td.sensor_width=36; td.clip_start=0.1; td.clip_end=3000
        top=bpy.data.objects.new("TopCam",td); c.objects.link(top)
    top.data.lens=TOP_LENS
    yaws=smooth(np.unwrap(wyaw),18,seg); dx,dy=np.sin(yaws),np.cos(yaws)
    tr=TR; carx=np.array(tr["car"]["x"]); cary=np.array(tr["car"]["y"]); cyw=smooth(np.unwrap(np.radians(tr["car"]["yaw"])),30,seg)
    ox,oy,oz=TOP_OFF; gx,gy,gz=TOP_TGT
    ca,sa=np.cos(cyw),np.sin(cyw)
    tx=carx+ca*ox+sa*oy; ty=cary-sa*ox+ca*oy; tz=np.full(N,oz)
    lx=carx+ca*gx+sa*gy; ly=cary-sa*gx+ca*gy; lz=np.full(N,gz)
    s6=np.where(seg==5)[0]; stop=s6[0]-1
    # 第六段：车停住处的固定全景（车坐标换算到世界，之后车开走、机位不动）
    sx,sy,syaw=bx[stop],by[stop],byaw[stop]; c6,s6a=math.cos(syaw),math.sin(syaw)
    px,py,pz=S6_OFF; qx,qy,qz=S6_TGT
    tx[s6]=sx+c6*px+s6a*py; ty[s6]=sy-s6a*px+c6*py; tz[s6]=pz
    lx[s6]=sx+c6*qx+s6a*qy; ly[s6]=sy-s6a*qx+c6*qy; lz[s6]=qz
    vx,vy,vz=lx-tx,ly-ty,lz-tz
    rz=np.arctan2(vy,vx)-np.pi/2; rx=np.arctan2(np.hypot(vx,vy),-vz)
    top.rotation_mode='XYZ'
    keys(top,"location",0,fr,tx[idx]); keys(top,"location",1,fr,ty[idx]); keys(top,"location",2,fr,tz[idx])
    keys(top,"rotation_euler",0,fr,rx[idx]); keys(top,"rotation_euler",1,fr,np.zeros(len(fr))); keys(top,"rotation_euler",2,fr,np.unwrap(rz)[idx])
    # 车外摄影师（S6）
    op=bpy.data.objects.get("OUT_operator")
    if not op:
        op=dup("A_operator_out","OUT_operator",coll("COM_PEOPLE"))
    s6=np.where(seg==5)[0]; ofx=wx-dx*0.28; ofy=wy-dy*0.28
    op.rotation_mode='XYZ'
    keys(op,"location",0,fr,ofx[idx]); keys(op,"location",1,fr,ofy[idx]); keys(op,"location",2,fr,np.clip(z-1.45,-0.5,0.05)[idx])
    keys(op,"rotation_euler",2,fr,(-yaws)[idx])
    vis_keys(op,[(int(s6[0])+1,N)])
    return True
# ---------------- 人物 ----------------
import dsj_rig as RG
HEIGHT={"theo":1.83,"julian":1.72,"miriam":1.62,"kee":1.68,"luke":1.80,"police":1.80,"director":1.76,"dp":1.78,"focus_puller":1.77,
        "attacker_a":1.78,"attacker_b":1.68,"attacker_c":1.80}
def rig_person(src,name,col,parent=None):
    """复制 Rodin 人物网格、蒙皮、建骨架；返回 (armature_obj, mesh_obj)"""
    H=HEIGHT[src]; m=dup("A_"+src,name+"_mesh",col,linked=False)
    RG.apply_weights(m,H)
    arm=RG.build_armature("ARM_"+src,H,bpy.context.scene)
    ao=bpy.data.objects.new(name,arm); col.objects.link(ao)
    m.parent=ao; mod=m.modifiers.new("arm","ARMATURE"); mod.object=ao
    if parent: ao.parent=parent
    bpy.context.view_layer.update()
    for pb in ao.pose.bones: pb.rotation_mode='QUATERNION'
    ao["H"]=H
    return ao,m
def set_pose(ao,dirs,frame=None):
    sol=RG.Solver(ao.data); q=sol.solve(dirs)
    for b,qq in q.items():
        pb=ao.pose.bones[b]; pb.rotation_quaternion=qq
        if frame is not None: pb.keyframe_insert("rotation_quaternion",frame=frame)
def seated_dirs(variant="sit"):
    d=RG.proc_pose("sit")
    V=Vector
    if variant=="sit_turn":   # 上身和头向后扭
        d["chest"]=(Quaternion((0,0,1),math.radians(70))@RG.REST["chest"]); d["head"]=V((0,-0.25,1)).normalized()
    if variant=="slump":      # 中弹后后仰
        d["spine"]=V((0,-0.45,1)).normalized(); d["chest"]=V((0,-0.6,1)).normalized(); d["neck"]=V((0.2,-0.8,0.6)).normalized(); d["head"]=d["neck"]
        d["upper_arm.L"]=V((-0.2,0.3,-1)).normalized(); d["upper_arm.R"]=V((0.2,0.3,-1)).normalized()
    if variant=="lean_fwd":
        d["spine"]=V((0,0.5,1)).normalized(); d["chest"]=V((0,0.7,1)).normalized()
        for s in "LR": d["upper_arm.%s"%s]=V((0,0.8,-0.4)).normalized(); d["forearm.%s"%s]=V((0,1,0.1)).normalized()
    if variant=="drive":
        for s,sx in (("L",-1),("R",1)): d["upper_arm.%s"%s]=V((sx*0.1,0.75,-0.55)).normalized(); d["forearm.%s"%s]=V((sx*-0.15,0.95,0.25)).normalized()
    if variant=="hands_up":
        for s,sx in (("L",-1),("R",1)): d["upper_arm.%s"%s]=V((0.35*sx,0.2,0.9)).normalized(); d["forearm.%s"%s]=V((0.1*sx,0.1,1)).normalized()
    return d
def build_people():
    c=coll("COM_PEOPLE"); clear_coll("COM_PEOPLE"); car=bpy.data.objects["CAR"]
    out={}
    for nm,(x,y) in SEATS.items():
        ao,m=rig_person(nm,"P_"+nm,c,car)
        H=ao["H"]; d=seated_dirs("drive" if nm=="luke" else "sit"); set_pose(ao,d)
        ao.location=(x,y+0.08,0.62-0.53*H); ao.rotation_mode='XYZ'
        out[nm]=ao
    return out
def stand_dirs(kind="stand",phase=0.0):
    V=Vector
    if kind in ("walk","run"): d=RG.proc_pose(kind,phase)
    elif kind=="aim": d=RG.proc_pose("aim")
    else: d=RG.default_dirs()
    if kind in ("stand","aim","lie"):
        for s,sx in (("L",-1),("R",1)):
            if kind=="aim" and s in "RL": continue
            d["upper_arm.%s"%s]=V((0.17*sx,0.02,-1)).normalized(); d["forearm.%s"%s]=V((0.1*sx,0.12,-1)).normalized()
    return d
def pose_track(ao,track,blend=5):
    """track: [(Blender帧, 姿态dict)]，在切换点前 blend 帧保持旧姿态"""
    sol=RG.Solver(ao.data); prev=None
    for fr,d in track:
        q=sol.solve(d)
        if prev is not None and fr-blend>1:
            for b,qq in prev.items():
                pb=ao.pose.bones[b]; pb.rotation_quaternion=qq; pb.keyframe_insert("rotation_quaternion",frame=fr-blend)
        for b,qq in q.items():
            pb=ao.pose.bones[b]; pb.rotation_quaternion=qq; pb.keyframe_insert("rotation_quaternion",frame=fr)
        prev=q
def actor_actions():
    P={n:bpy.data.objects["P_"+n] for n in SEATS}
    S=seated_dirs
    pose_track(P["julian"],[(1,S("sit")),(F("26:18.0"),S("sit_turn")),(F("27:41.0"),S("sit")),(F("28:22.6"),S("slump"))])
    lb=S("drive"); lt=S("drive"); lt["chest"]=Quaternion((0,0,1),math.radians(-60))@RG.REST["chest"]; lt["head"]=Vector((0.6,-0.6,0.5)).normalized()
    pose_track(P["luke"],[(1,lb),(F("27:53.0"),lt),(F("28:42.0"),lb)])
    pose_track(P["theo"],[(1,S("sit")),(F("27:12.0"),S("sit")),(F("28:24.0"),S("lean_fwd"))])
    pose_track(P["miriam"],[(1,S("sit")),(F("29:39.5"),S("hands_up")),(F("29:52.5"),S("sit"))])
    pose_track(P["kee"],[(1,S("sit"))])
    # 朱利安中弹后向后靠在西奥身上：身体后移、后仰
    jl=P["julian"]; x,y=SEATS["julian"]; H=jl["H"]; z0=0.62-0.53*H
    keys(jl,"location",1,[1,F("28:22.6"),F("28:26.0")],[y+0.08,y+0.08,y-0.5])
    keys(jl,"location",2,[1,F("28:22.6"),F("28:26.0")],[z0,z0,z0+0.05])
    keys(jl,"rotation_euler",0,[1,F("28:22.6"),F("28:26.0")],[0,0,math.radians(-42)])
    # 西奥出车门（S6 换成站立的西奥）、卢克下车
    for n in ("theo","luke"):
        ao=P[n]; m=bpy.data.objects["P_%s_mesh"%n]
        rng=[(1,F("29:52.6")),(F("30:03.2"),N)] if n=="theo" else [(1,F("29:52.4")),(F("30:03.2"),N)]
        vis_keys(m,rng)
    # 座位上的人轻微晃动/转身（伏击段幅度更大），整体看得出车内很激烈
    rng=np.random.default_rng(11)
    for n,ao in P.items():
        fr=np.arange(1,N+1,10,dtype=np.float32); t=1570+(fr-1+OFF)*FD/FN
        amp=np.where((t>1662)&(t<1730),28,np.where((t>1730)&(t<1793),14,6))
        base=np.cumsum(rng.normal(0,0.35,len(fr))); base=(base-np.convolve(base,np.ones(15)/15,mode='same'))
        keys(ao,"rotation_euler",2,fr,np.radians(np.clip(base*amp/2.5,-amp,amp)))
    # 座椅放倒：第四段西奥身前（朱利安座椅靠背后倒）给摄影机让路
    hj=bpy.data.objects["SEAT_hinge_julian"]
    keys(hj,"rotation_euler",0,[1,F("28:22.6"),F("28:26.0")],[math.radians(-8),math.radians(-8),math.radians(-48)])
    hm=bpy.data.objects["SEAT_hinge_miriam"]
    keys(hm,"rotation_euler",0,[1,F("27:36.5"),F("27:38.0"),F("27:41.0"),F("27:42.5")],[math.radians(-8),math.radians(-8),math.radians(-40),math.radians(-40),math.radians(-8)])
# ---------------- 车外：四个拍摄地 ----------------
LOCS={ # 名字: (x中心, y0, y1, 路面宽, 路面颜色, 树型, 中线)
 "L1":(-1.8+1.8,-60,1010,6.4,(0.10,0.105,0.11),"broad",False),
 "L2":(2000,-330,140,4.6,(0.42,0.38,0.31),"pine",False),
 "L3":(4000,-330,60,4.0,(0.33,0.29,0.22),"fern",False),
 "L4":(6000,-330,170,6.8,(0.085,0.09,0.095),"broad",True),
}
def tree_protos():
    c=coll("COM_TREE_PROTO"); c.hide_render=False
    if bpy.data.objects.get("TP_broad_0"): return c
    trunk=cmat((0.16,0.12,0.09)); leaf=cmat((0.13,0.22,0.09),rough=0.9); leaf2=cmat((0.18,0.26,0.1),rough=0.9); pine=cmat((0.08,0.15,0.08),rough=0.9); fern=cmat((0.2,0.3,0.1),rough=0.9)
    for i,(h,r,lm) in enumerate([(9,3.2,leaf),(12,4.0,leaf2),(7,2.6,leaf)]):
        o=cyl("TP_broad_%d"%i,(0,0,0),(0,0,h*0.55),0.18+0.04*i,trunk,col=c)
        me=bpy.data.meshes.new("crown"); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r); bm.to_mesh(me); bm.free()
        cr=bpy.data.objects.new("TP_broad_%d_c"%i,me); c.objects.link(cr); cr.parent=o; cr.location=(0,0,h*0.42+r*0.6); cr.scale=(1,1,0.85); me.materials.append(lm)
    for i,h in enumerate([18,22,15]):
        o=cyl("TP_pine_%d"%i,(0,0,0),(0,0,h),0.16+0.03*i,trunk,col=c,verts=8)
        me=bpy.data.meshes.new("pcr"); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=2.2,radius2=0.2,depth=h*0.35); bm.to_mesh(me); bm.free()
        cr=bpy.data.objects.new("TP_pine_%d_c"%i,me); c.objects.link(cr); cr.parent=o; cr.location=(0,0,h*0.8); me.materials.append(pine)
    for i in range(2):
        me=bpy.data.meshes.new("fern"); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=0.7); bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new("TP_fern_%d"%i,me); c.objects.link(o); o.scale=(1.3,1.3,0.45); me.materials.append(fern)
    # 原型集合放远处并隐藏渲染（实例仍可渲染）
    for o in c.objects:
        if o.parent is None: o.location.x+=-9000
    return c
def scatter(name,origin,y0,y1,xin,xout,spacing,protos,col,seed=1,zscale=(0.8,1.25)):
    rng=np.random.default_rng(seed); objs=[]
    ys=np.arange(y0,y1,spacing)
    for side in (-1,1):
        for y in ys:
            for k in range(3):
                x=origin+side*(xin+rng.uniform(0,xout-xin)); yy=y+rng.uniform(-spacing/2,spacing/2)
                p=bpy.data.objects[protos[rng.integers(len(protos))]]
                inst=bpy.data.objects.new("%s_%d"%(name,len(objs)),None); inst.instance_type='COLLECTION'
                inst.instance_collection=_proto_coll(p.name); col.objects.link(inst)
                inst.location=(x,yy,0); s=rng.uniform(*zscale); inst.scale=(s,s,s); inst.rotation_euler=(0,0,rng.uniform(0,6.28))
                objs.append(inst)
    return objs
def _proto_coll(pname):
    cn="TPC_"+pname; c=bpy.data.collections.get(cn)
    if c: return c
    c=bpy.data.collections.new(cn); src=bpy.data.objects[pname]
    o=src.copy(); o.location=(0,0,0); c.objects.link(o)
    for ch in src.children:
        cc=ch.copy(); cc.parent=o; c.objects.link(cc)
    return c
def build_world():
    sc=scene(); w=bpy.data.worlds.get("COM_world") or bpy.data.worlds.new("COM_world"); sc.world=w; w.use_nodes=True
    nt=w.node_tree; bg=nt.nodes.get("Background"); bg.inputs[0].default_value=(0.62,0.66,0.68,1); bg.inputs[1].default_value=1.1
    sun=bpy.data.objects.get("COM_sun")
    if not sun:
        ld=bpy.data.lights.new("COM_sun","SUN"); ld.energy=2.2; ld.angle=math.radians(25); sun=bpy.data.objects.new("COM_sun",ld); coll("COM_CAMS").objects.link(sun)
    sun.rotation_euler=(math.radians(50),0,math.radians(30))
    try: sc.eevee.use_shadows=True
    except Exception: pass
    sc.view_settings.view_transform='AgX'
    tree_protos(); c=coll("COM_WORLD"); clear_coll("COM_WORLD")
    grass=cmat((0.16,0.2,0.09),rough=0.95); edge=cmat((0.85,0.85,0.8),rough=0.6)
    for L,(xc,y0,y1,wd,rc,tt,mid) in LOCS.items():
        box("GROUND_"+L,(xc,(y0+y1)/2,-0.02),120,y1-y0+60,0.02,grass,col=c)
        box("ROAD_"+L,(xc,(y0+y1)/2,0.0),wd,y1-y0,0.02,cmat(rc,rough=0.9),col=c)
        if mid:
            for y in np.arange(y0,y1,9.0): box("DASH_%s_%d"%(L,int(y)),(xc,y,0.015),0.12,3.0,0.01,edge,col=c)
            for sx in (-1,1): box("EDGE_%s_%d"%(L,sx),(xc+sx*(wd/2-0.2),(y0+y1)/2,0.015),0.12,y1-y0,0.01,edge,col=c)
        protos={"broad":["TP_broad_0","TP_broad_1","TP_broad_2"],"pine":["TP_pine_0","TP_pine_1","TP_pine_2"],"fern":["TP_broad_0","TP_broad_2","TP_fern_0","TP_fern_1"]}[tt]
        scatter("TREE_"+L,xc,y0,y1,wd/2+(8.0 if tt!="pine" else 5.0),wd/2+28,7.0 if tt!="pine" else 5.0,protos,c,seed=hash(L)%100)
        if tt in ("pine","fern"):
            scatter("FERN_"+L,xc,y0,y1,wd/2+0.8,wd/2+8,3.0,["TP_fern_0","TP_fern_1"],c,seed=7+len(L))
    return True
# ---------------- 车外人物和车辆 ----------------
def car_pose(f):  # Blender 帧 -> (x,y,yaw弧度)
    tr=TR or load_traj(); i=int(np.clip(f-1,0,N-1)); return tr["car"]["x"][i],tr["car"]["y"][i],math.radians(tr["car"]["yaw"][i])
def car2w(f,lx,ly):
    x,y,a=car_pose(f); return (x+math.cos(a)*lx+math.sin(a)*ly, y-math.sin(a)*lx+math.cos(a)*ly)
def path_keys(o,pts,zs=None,face=None):
    """pts: [(帧, 世界x, 世界y)]；朝向自动取运动方向（或 face 角度）"""
    fr=[p[0] for p in pts]; xs=[p[1] for p in pts]; ys=[p[2] for p in pts]
    keys(o,"location",0,fr,xs); keys(o,"location",1,fr,ys); keys(o,"location",2,fr,zs or [0]*len(fr))
    yaw=[]
    for i in range(len(pts)):
        j=min(i+1,len(pts)-1); k=max(i-1,0)
        dx,dy=xs[j]-xs[k],ys[j]-ys[k]
        yaw.append(face if face is not None else (math.atan2(dx,dy) if abs(dx)+abs(dy)>1e-3 else (yaw[-1] if yaw else 0)))
    o.rotation_mode='XYZ'; keys(o,"rotation_euler",2,fr,[-a for a in np.unwrap(yaw)])
def run_cycle(ao,f0,f1,kind="run",period=16):
    sol=RG.Solver(ao.data)
    for f in range(int(f0),int(f1),4):
        q=sol.solve(stand_dirs(kind,2*math.pi*(f-f0)/period))
        for b,qq in q.items():
            pb=ao.pose.bones[b]; pb.rotation_quaternion=qq; pb.keyframe_insert("rotation_quaternion",frame=f)
def _set_face(o,pairs):
    """在已有朝向曲线上，把站定的区间改成固定朝向"""
    fc=None
    from bpy_extras import anim_utils
    bag=anim_utils.action_ensure_channelbag_for_slot(o.animation_data.action,o.animation_data.action_slot)
    fc=bag.fcurves.find("rotation_euler",index=2)
    (a,ya),(b,yb)=pairs
    for kp in list(fc.keyframe_points):
        if a<=kp.co[0]<=b: kp.co[1]=-ya; kp.handle_left[1]=-ya; kp.handle_right[1]=-ya
    for f_,y_ in ((a,ya),(b,yb)): fc.keyframe_points.insert(f_,-y_)
    fc.update()
def build_extras():
    c=coll("COM_EXTRAS"); clear_coll("COM_EXTRAS"); rng=np.random.default_rng(5)
    # 着火的车：27:46 从左侧林子滚到路上，停在车前 20 m
    fs=F("27:49.5"); sx,sy=car2w(fs,0,20)
    bc=dup("A_burncar","X_burncar",c); bc.rotation_mode='XYZ'
    keys(bc,"location",0,[F("27:45.5"),F("27:48.5")],[sx-9,sx+0.5]); keys(bc,"location",1,[F("27:45.5"),F("27:48.5")],[sy+2,sy]); keys(bc,"rotation_euler",2,[1,F("27:48.5")],[math.radians(70),math.radians(78)])
    vis_keys(bc,[(F("27:41.2"),F("28:42.5"))])
    fire=cmat((1.0,0.45,0.08),emit=(1.0,0.42,0.06,25.0),alpha=0.85)
    for i in range(7):
        me=bpy.data.meshes.new("flame"); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=0.5,radius2=0.0,depth=1.6); bm.to_mesh(me); bm.free()
        fl=bpy.data.objects.new("X_flame_%d"%i,me); c.objects.link(fl); fl.parent=bc; fl.location=(rng.uniform(-0.7,0.7),rng.uniform(-1.6,1.6),1.4); me.materials.append(fire)
        fr=np.arange(F("27:46"),F("28:42"),3); keys(fl,"scale",2,fr,rng.uniform(0.6,1.5,len(fr))); keys(fl,"scale",0,fr,rng.uniform(0.7,1.2,len(fr)))
    # 人群：12 个袭击者，27:54 从两侧林子冲出，围住车，28:09 后被甩开
    crowd=[]
    for i in range(12):
        src=["attacker_a","attacker_b","attacker_c"][i%3]; ao,m=rig_person(src,"X_att_%d"%i,c)
        side=-1 if i%2==0 else 1; off=(side*rng.uniform(1.3,2.2), rng.uniform(-1.5,2.8))
        f_a,f_b,f_c,f_d=F("27:53.0")+rng.integers(0,30),F("27:58.0")+rng.integers(0,24),F("28:09.0"),F("28:22.0")
        p0=car2w(f_a,side*rng.uniform(9,16),rng.uniform(-2,14)); p1=car2w(f_b,*off); p2=car2w(f_c,off[0]*1.2,off[1]+1)
        # 车加速倒车后，人群以 5 m/s 追，越落越远
        p3=(p2[0]+side*rng.uniform(0,2), p2[1]-5.0*(f_d-f_c)/23.976)
        pts=[(F("27:41.2"),*p0),(f_a,*p0),(f_b,*p1)]
        for f in range(f_b+12,f_c,12): pts.append((f,*car2w(f,off[0]+rng.uniform(-0.2,0.2),off[1]+rng.uniform(-0.3,0.3))))
        pts+= [(f_c,*p2),(f_d,*p3)]
        path_keys(ao,pts); run_cycle(ao,f_a,f_d,"run")
        vis_keys(m,[(f_a,F("28:23.2"))]); crowd.append(ao)
    # 两人摩托：28:13 从前方追来，28:16–28:22 贴在左侧窗外开枪，28:26–28:33 再贴左侧，28:33 被车门撞倒
    mo=dup("A_moto_riders","X_moto",c); pts=[]
    pts.append((F("28:12.5"),*car2w(F("28:12.5"),-0.6,40)))
    for t,(lx,ly) in [("28:15.0",(-1.4,8)),("28:16.5",(-1.9,1.2)),("28:22.0",(-1.9,0.8)),("28:24.0",(-2.4,4)),("28:27.0",(-1.9,0.2)),("28:33.0",(-1.9,-0.2))]:
        pts.append((F(t),*car2w(F(t),lx,ly)))
    crash=car2w(F("28:33.0"),-2.2,-0.2); pts+=[(F("28:33.5"),crash[0]-0.6,crash[1]-2.0),(F("28:36"),crash[0]-1.2,crash[1]-4.0)]
    path_keys(mo,pts,face=None)
    mo.rotation_mode='XYZ'; keys(mo,"rotation_euler",1,[F("28:33.0"),F("28:34.0")],[0,math.radians(-80)])
    vis_keys(mo,[(F("28:12.5"),F("28:42.5"))])
    # 警车与警察（第五、六段）：警车迎面开过→调头→停在车后右车道；两名警察走到司机（右侧）窗外举枪；被打死后倒在右车道
    van1=dup("A_police_van","X_van1",c); van2=dup("A_police_van","X_van2",c); pc=dup("A_police_car","X_pcar",c)
    fpass=F("29:13.3"); stop=F("29:37.5")
    for o,dl,stopxy in ((pc,0,(3.6,-9.5)),(van1,9,(0.0,-17)),(van2,18,(3.6,-25))):
        a=car2w(fpass-60,5.5,60+dl); b=car2w(fpass,5.5,dl-2); cc=car2w(fpass+70,5.5,dl-60)
        pts=[(fpass-60,*a),(fpass,*b),(fpass+70,*cc),(F("29:22"),*car2w(F("29:22"),3.6,-40-dl)),(F("29:33"),*car2w(F("29:33"),stopxy[0],stopxy[1]-6)),(stop,*car2w(stop,*stopxy))]
        path_keys(o,pts); vis_keys(o,[(F("29:09.6"),N)])
    for i,((sx,sy),(lx,ly),(bx_,by_)) in enumerate([((3.0,-8.0),(2.6,0.9),(2.3,0.6)),((4.1,-8.0),(3.1,-0.5),(3.0,-1.2))]):
        ao,m=rig_person("police","X_cop_%d"%i,c)
        st=car2w(F("29:38.5"),sx,sy); aim=car2w(F("29:43.5"),lx,ly)
        path_keys(ao,[(F("29:38.5"),*st),(F("29:43.5"),*aim),(F("29:52.3"),*aim)])
        run_cycle(ao,F("29:38.5"),F("29:43.5"),"walk",period=22)
        pose_track(ao,[(F("29:43.5"),stand_dirs("aim"))],blend=3)
        cx,cy=car2w(F("29:43.5"),0.45,0.3); yaw=math.atan2(cx-aim[0],cy-aim[1]); keys(ao,"rotation_euler",2,[F("29:43.5"),F("29:52.3")],[-yaw,-yaw])
        vis_keys(m,[(F("29:38.5"),F("29:52.4"))])
        body=dup("A_police","X_body_%d"%i,c); bxy=car2w(F("29:52.5"),bx_,by_)
        body.location=(bxy[0],bxy[1],0.18); body.rotation_euler=(math.radians(-90),0,math.radians(-15+35*i))
        vis_keys(body,[(F("29:52.5"),N)])
    # 车外的西奥和卢克（第六段）：西奥从左后门下车、卢克从司机门下车绕到车后，两人相向而立
    th,thm=rig_person("theo","X_theo_out",c); lk,lkm=rig_person("luke","X_luke_out",c)
    T1,T2,T3,T4=F("29:52.6"),F("29:55.5"),F("30:00.5"),F("30:02.8")
    tA=car2w(T1,-1.0,-0.6); tB=car2w(T2,-1.5,-2.3)
    path_keys(th,[(T1,*tA),(T2,*tB),(T3,*tB),(T4,*car2w(T4,-1.0,-0.65))]); run_cycle(th,T1,T2,"walk",period=24); run_cycle(th,T3,F("30:03"),"walk",period=24)
    L1,L2,L3,L4=F("29:52.4"),F("29:55.0"),F("30:00.0"),F("30:03.0")
    lA=car2w(L1,1.15,0.3); lM=car2w(L1+30,1.4,-2.6); lB=car2w(L2,0.5,-4.6)
    path_keys(lk,[(L1,*lA),(L1+30,*lM),(L2,*lB),(L3,*lB),(L3+40,*car2w(L3,1.4,-2.0)),(L4,*car2w(L4,1.15,0.3))]); run_cycle(lk,L1,L2,"walk",period=20); run_cycle(lk,L3,L4,"walk",period=20)
    # 站定时两人相向
    yt=math.atan2(lB[0]-tB[0],lB[1]-tB[1]); yl=math.atan2(tB[0]-lB[0],tB[1]-lB[1])
    keys(th,"rotation_euler",2,[T2,T2+6,T3-6,T3],[-yt,-yt,-yt,-yt]) if False else None
    _set_face(th,[(T2+4,yt),(T3-2,yt)]); _set_face(lk,[(L2+4,yl),(L3-2,yl)])
    vis_keys(thm,[(T1,F("30:03.1"))]); vis_keys(lkm,[(L1,F("30:03.1"))])
    return True
# ---------------- 车顶剧组 ----------------
def build_crew():
    c=coll("COM_CREW"); clear_coll("COM_CREW"); car=bpy.data.objects["CAR"]
    spec=[("director","CREW_director",(-0.7,-2.45),"sit",0),("dp","CREW_dp",(0.7,-2.4),"sit",0),("focus_puller","CREW_focus",(0.25,-2.5),"sit",0),("dp","CREW_remote_op",(0,-1.9),"sit",0)]
    for src,nm,(x,y),kind,yaw in spec:
        ao,m=rig_person(src,nm,c,car); H=ao["H"]
        if kind=="sit":
            d=seated_dirs("sit"); set_pose(ao,d); ao.location=(x,y,RAILZ+0.15+0.08-0.53*H)
        else:
            set_pose(ao,stand_dirs("stand")); ao.location=(x,y,RAILZ+0.15)
        ao.rotation_euler=(0,0,math.radians(yaw))
    return True
# ---------------- 第六段：正常车（有车顶、没有拍摄装置）+ 车外摄影机光锥 ----------------
def s6_setup():
    car=bpy.data.objects["CAR"]; c=bpy.data.collections["COM_CAR"]; S6A=5231
    o=bpy.data.objects.get("CAR_body_full")
    if o: bpy.data.objects.remove(o,do_unlink=True)
    src=bpy.data.objects["A_car_multipla"]; full=src.copy(); full.data=src.data.copy(); full.name="CAR_body_full"
    for k in list(full.keys()):
        if k=="com_norm": del full[k]
    full.rotation_mode='XYZ'; full.location=(0,0,0); full.rotation_euler=(0,0,0); full.scale=(1,1,1)
    full.data.transform(Matrix.Diagonal((0.85,1.0,0.9,1.0))); c.objects.link(full); full.parent=car
    vis_keys(full,[(S6A,N)]); vis_keys(bpy.data.objects["CAR_body"],[(1,S6A-1)])
    for cn in ("COM_RIG","COM_CREW"):
        for ob in bpy.data.collections[cn].all_objects:
            if ob.type=="MESH" and not ob.name.startswith("RIG_frustum"): vis_keys(ob,[(1,S6A-1)])
    vis_keys(bpy.data.objects["WS_glass"],[(1,S6A-1)])
    cam=bpy.data.objects["CHK_FilmCam"]; cc=coll("COM_CAMS")
    for nm in ("OUT_frustum","OUT_frustum_wire"):
        x=bpy.data.objects.get(nm)
        if x: bpy.data.objects.remove(x,do_unlink=True)
    fr=frustum("OUT_frustum",cam,cc,SEGC[5],length=2.6,hfov=56)
    for nm in ("OUT_frustum","OUT_frustum_wire"):
        x=bpy.data.objects[nm]; x.rotation_mode='XYZ'; x.rotation_euler=(math.radians(-90),0,0); vis_keys(x,[(S6A,N)])
    return True

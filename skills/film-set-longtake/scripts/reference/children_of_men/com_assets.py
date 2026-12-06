# 资产归一化：朝向 +Y、原点在底面中心、真实尺寸、减面到约 5 万面，放进 COM_ASSETS 集合（隐藏）
import bpy, math
from mathutils import Vector, Matrix
SPEC={ # name: (目标尺寸轴, 目标长度m, 绕Z旋转度, 减面后面数)
 "A_car_multipla":("y",4.00,180,60000),
 "A_theo":("z",1.83,180,40000),"A_julian":("z",1.72,180,40000),"A_miriam":("z",1.62,180,40000),"A_kee":("z",1.68,180,40000),
 "A_luke":("z",1.80,180,40000),"A_police":("z",1.80,180,30000),"A_director":("z",1.76,180,30000),"A_dp":("z",1.78,180,30000),
 "A_focus_puller":("z",1.77,180,30000),"A_operator_out":("z",1.80,180,30000),"A_attacker_a":("z",1.78,180,25000),
 "A_attacker_b":("z",1.68,180,25000),"A_attacker_c":("z",1.80,180,25000),
 "A_sparrow_head":("z",0.62,0,30000),"A_driver_pod":("y",1.95,0,30000),"A_moto_riders":("y",2.15,0,40000),
 "A_burncar":("y",4.40,0,40000),"A_police_van":("y",5.90,0,40000),"A_police_car":("y",4.70,0,40000),
}
def coll():
    c=bpy.data.collections.get("COM_ASSETS")
    if not c:
        c=bpy.data.collections.new("COM_ASSETS"); bpy.context.scene.collection.children.link(c)
    return c
def normalize(name):
    o=bpy.data.objects.get(name)
    if not o or o.get("com_norm"): return None
    axis,L,rz,faces=SPEC[name]
    o.rotation_euler=(0,0,0); o.location=(0,0,0); o.scale=(1,1,1)
    me=o.data
    me.transform(Matrix.Rotation(math.radians(rz),4,'Z'))
    vs=[v.co for v in me.vertices]
    mn=Vector((min(v.x for v in vs),min(v.y for v in vs),min(v.z for v in vs))); mx=Vector((max(v.x for v in vs),max(v.y for v in vs),max(v.z for v in vs)))
    size={"x":mx.x-mn.x,"y":mx.y-mn.y,"z":mx.z-mn.z}[axis]; s=L/size
    c=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z))
    me.transform(Matrix.Translation(-c)); me.transform(Matrix.Scale(s,4))
    if len(me.polygons)>faces*1.2:
        m=o.modifiers.new("dec","DECIMATE"); m.ratio=faces/len(me.polygons)
        with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier="dec")
    for c0 in list(o.users_collection): c0.objects.unlink(o)
    coll().objects.link(o); o["com_norm"]=1
    i=list(SPEC).index(name); o.location=(60+ (i%5)*6, (i//5)*6, 0)
    return tuple(round(v,2) for v in o.dimensions)
def run_all():
    out={}
    for n in SPEC:
        r=normalize(n)
        if r: out[n]=r
    return out

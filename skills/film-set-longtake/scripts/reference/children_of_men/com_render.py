# 全片渲染（TopCam，1080×630），timer 分批；每帧同时记录说明文字锚点在画面中的位置
import bpy, os, time, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
W="/Users/<you>/Downloads/电影拍摄还原/人类之子/work/"
OUT=W+"render_full"; F0,F1=1,5941; TICK=6
os.makedirs(OUT,exist_ok=True)
sc=bpy.data.scenes["COM"]
sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=92
sc.render.resolution_x=1080; sc.render.resolution_y=630; sc.render.resolution_percentage=100
sc.eevee.taa_render_samples=16
ANCH={"rail":("RIG_rail_1",(0,0.6,0)),"cabin":("RIG_cabin",(0,0,0.3)),"ledge":("CREW_dp",(0,0,1.0)),"head":("RIG_head",(0,0,0)),
      "seat":("SEAT_hinge_miriam",(0,0,0.45)),"pod_r":("RIG_pod_rear",(0,0,0.35)),"pod_f":("RIG_pod_front",(0,-0.75,0.3)),"ws":("WS_glass",(0,0,0)),"op":("OUT_operator",(0,0,1.6))}
ns=bpy.app.driver_namespace; st=ns.setdefault("com_status",{})
state={"f":F0,"t0":time.time()}
af=open(OUT+"/_anchors.jsonl","a")
def _tick():
    try:
        sc.camera=bpy.data.objects["TopCam"]; n=0
        while state["f"]<=F1 and n<TICK:
            f=state["f"]; p=os.path.join(OUT,"%05d.jpg"%f)
            if not os.path.exists(p):
                sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True,scene=sc.name); n+=1
                cam=sc.camera; rec={"f":f}
                for k,(nm,off) in ANCH.items():
                    o=bpy.data.objects.get(nm)
                    if not o: continue
                    v=world_to_camera_view(sc,cam,o.matrix_world @ Vector(off))
                    rec[k]=[round(v.x*1080,1),round((1-v.y)*630,1),round(v.z,2)]
                af.write(json.dumps(rec)+"\n"); af.flush()
            state["f"]+=1
        st["render"]="%d/%d %.0fs"%(state["f"]-1,F1,time.time()-state["t0"])
        if state["f"]>F1:
            open(os.path.join(OUT,"_DONE"),"w").write("%.0fs"%(time.time()-state["t0"])); st["render"]="DONE"; return None
        return 0.02
    except Exception as e:
        import traceback; st["render"]="ERR "+traceback.format_exc()[-600:]; return None
ns["com_render_tick"]=_tick
bpy.app.timers.register(_tick,first_interval=0.5)
print("render started")

"""GPT-image-2 (MuleRouter) refs for Children of Men car long take. Run: MR_KEY=... python gen_refs.py <work dir> [names]"""
import sys, os, json, time, base64, urllib.request, threading
from PIL import Image
ROOT=sys.argv[1]; KEY=os.environ["MR_KEY"]
FR=os.path.join(ROOT,"assets","frames"); CR=os.path.join(ROOT,"assets","crops"); OUT=os.path.join(ROOT,"assets","refs")
os.makedirs(CR,exist_ok=True); os.makedirs(OUT,exist_ok=True)
TASKS=os.path.join(OUT,"tasks.json"); BASE="https://api.mulerouter.ai/vendors/openai/v1/gpt-image-2"; lock=threading.Lock()
CROPS={"car_rear":("1806",(110,0,980,544)),"car_rear2":("1808",(120,0,960,544)),"theo":("1795",(560,30,1024,544)),
 "julian":("1585.5",(600,60,1024,520)),"miriam":("1617",(220,90,570,520)),"kee":("1585.5",(30,110,300,500)),
 "luke":("1747.5",(0,0,820,520)),"police":("1786",(560,130,910,540)),"moto":("1697",(420,130,920,520)),
 "attackers":("1688.5",(0,130,1024,540)),"burncar":("1669.5",(0,130,1024,470))}
for k,(t,b) in CROPS.items():
    p=os.path.join(CR,k+".jpg")
    if not os.path.exists(p): Image.open(os.path.join(FR,"t%s.jpg"%t)).crop(b).save(p,quality=95)
OBJ=("Studio product photograph of ONE object on a plain light-grey seamless background, the whole object fully visible and centred, "
     "three-quarter view from slightly above, soft even lighting, no people unless stated, no text overlays, photorealistic, clean silhouette, suitable as a reference for 3D modelling.")
APOSE=("Full-body character reference of ONE person standing in a clear A-pose: both arms held straight out and down at about 45 degrees away from the body with a wide gap between arms and torso, "
       "open hands, feet shoulder-width apart, facing the camera straight on, whole body from head to shoes visible and centred, plain light-grey seamless background, soft even lighting, photorealistic, "
       "an original generic face that is NOT a likeness of any real person or actor, no other people, suitable as a reference for 3D modelling and rigging.")
A={
 "car_multipla":("edit",["car_rear","car_rear2"],"Using the photos only as reference for the exact vehicle: a dirty grey-green 2000s Fiat Multipla-style compact MPV with a tall glasshouse, 3+3 seating, dusty paintwork, a round crest logo and the small words 'BIOLOGY INSTITUTE' on the rear, yellow rear number plate. Show the complete car from a front three-quarter view, all doors closed, wheels visible. "+OBJ),
 "rig_hframe":("gen",None,"A film camera car rig: an H-shaped frame made of three long matte-black carbon-fibre camera tracks (two parallel 3.2 m tracks and one 1.8 m cross track riding on them), with compact motorised power-slide dollies and belt drives, mounted on four white vertical aluminium support posts, plus a small translucent white plastic operator cabin at one end. No car, no camera. "+OBJ),
 "sparrow_head":("gen",None,"A compact carbon-fibre remote camera head (two-axis pan/tilt, underslung) holding an ARRI 235 compact 35mm film camera with a 400-foot magazine and a short wide prime lens, hanging upside-down below a small dolly plate. "+OBJ),
 "driver_pod":("gen",None,"A stunt driver in a black fire-proof race suit and black helmet lying almost flat on his stomach inside a very low, narrow open steel driving pod with a small steering wheel and pedals, like a land luge with controls; the pod is about 0.4 m tall and 0.7 m wide. "+OBJ),
 "theo":("edit",["theo"],"Character costume reference based on the photo's clothing only: a tired British man in his forties, short dark hair, stubble, dark charcoal wool overcoat over a dark open-collar shirt, dark trousers and dark leather shoes. "+APOSE),
 "julian":("edit",["julian"],"Character costume reference based on the photo's clothing only: a woman in her forties with long straight auburn-red hair, a brown belted wool coat over a cream blouse, dark trousers, brown boots. "+APOSE),
 "miriam":("edit",["miriam"],"Character costume reference based on the photo's clothing only: a stout British woman in her fifties with long grey-brown dreadlocks, a pale lilac-beige quilted coat, a long brown-orange patterned scarf, dark trousers, sturdy shoes. "+APOSE),
 "kee":("edit",["kee"],"Character costume reference based on the photo's clothing only: a young Black woman of about twenty, hair tied back, a dark brown hooded jacket over layered dark clothes, dark trousers, worn trainers. "+APOSE),
 "luke":("edit",["luke"],"Character costume reference based on the photo's clothing only: a Black man in his thirties with short hair, a black leather jacket over a dark shirt, dark trousers, black shoes. "+APOSE),
 "police":("edit",["police"],"Character costume reference based on the photo's clothing only: a British police officer of a near-future 2027 setting, dark navy uniform jacket with reflective trim, flat peaked police cap with checkered band, utility belt, black boots, holding nothing. "+APOSE),
 "director":("gen",None,"A film director on location in the mid-2000s: man in his forties with dark curly hair and a short beard, black fleece jacket, dark cargo trousers, hiking boots, headphones around the neck. "+APOSE),
 "dp":("gen",None,"A film cinematographer on location: man in his forties with short dark hair, black waterproof jacket, dark trousers, boots, a light meter on a lanyard. "+APOSE),
 "focus_puller":("gen",None,"A film camera assistant (focus puller) on location: man in his thirties, grey hoodie under a black utility vest with tape rolls, dark trousers, boots, holding a small wireless follow-focus hand unit. "+APOSE),
 "operator_out":("gen",None,"A film camera operator in the mid-2000s holding a compact 35mm film camera on his shoulder, black jacket, dark trousers, boots, cap worn backwards; standing, ready to walk. Whole body visible, front three-quarter view, plain light-grey seamless background, soft even lighting, photorealistic, an original generic face, no other people, suitable as a reference for 3D modelling."),
 "moto_riders":("edit",["moto"],"Based on the photo: a battered dark off-road motorcycle with TWO riders seated on it, both in black leather jackets and dark full-face helmets with goggles, the rear rider holding a pistol pointed down. Side three-quarter view of the whole bike and riders. "+OBJ),
 "attacker_a":("edit",["attackers"],"Character costume reference based on the clothing of the ragged rioters in the photo: a scruffy young man in a torn khaki parka, beanie hat, dirty jeans and boots, holding a wooden club. "+APOSE),
 "attacker_b":("edit",["attackers"],"Character costume reference based on the clothing of the ragged rioters in the photo: a young woman with messy blonde hair, worn grey hoodie, layered dirty clothes, cargo trousers, boots, empty hands. "+APOSE),
 "attacker_c":("edit",["attackers"],"Character costume reference based on the clothing of the ragged rioters in the photo: a bald bearded man in a dark green military jacket and dark trousers, boots, holding a bottle with a rag in it. "+APOSE),
 "burncar":("edit",["burncar"],"Based on the photo: a burnt-out wrecked 1990s European saloon car, scorched black and rust-orange paint, broken windows, no flames, sitting on its wheels. "+OBJ),
 "police_van":("gen",None,"A British police van of a near-future 2027 setting based on a 2000s Ford Transit high-roof van: white with bright yellow-and-blue Battenburg checks along the sides, blue roof light bar, the word POLICE on the bonnet, slightly dirty. "+OBJ),
 "police_car":("gen",None,"A British police patrol car of a near-future 2027 setting based on a 2000s Vauxhall Vectra estate: white with yellow-and-blue Battenburg checks, roof light bar, slightly dirty. "+OBJ),
}
def load():
    try: return json.load(open(TASKS))
    except Exception: return {}
def save(n,rec):
    with lock: t=load(); t[n]=rec; json.dump(t,open(TASKS,"w"),indent=1)
def log(*a):
    with lock: open(os.path.join(OUT,"log.txt"),"a").write(time.strftime("%H:%M:%S ")+" ".join(map(str,a))+"\n")
def req(m,u,b=None):
    r=urllib.request.Request(u,data=json.dumps(b).encode() if b is not None else None,method=m,headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json","User-Agent":"Mozilla/5.0 (Macintosh) com-refs/1.0"})
    with urllib.request.urlopen(r,timeout=120) as f: return json.loads(f.read().decode())
def b64(n): return "data:image/jpeg;base64,"+base64.b64encode(open(os.path.join(CR,n+".jpg"),"rb").read()).decode()
def run(n):
    png=os.path.join(OUT,n+".png")
    if os.path.exists(png): log("skip",n); return
    kind,crops,prompt=A[n]; rec=load().get(n)
    if not rec or rec.get("status")=="failed":
        for k in range(3):
            try:
                body={"prompt":prompt,"size":"1024x1024","n":1,"format":"png"}
                if kind=="gen": body["quality"]="high"; r=req("POST",BASE+"/generation",body)
                else: body["images"]=[b64(c) for c in crops]; r=req("POST",BASE+"/edit",body)
                rec={"kind":kind,"id":r["task_info"]["id"],"status":"submitted"}; save(n,rec); log("submit",n,rec["id"]); break
            except Exception as e: log("submit-err",n,repr(e)[:300]); time.sleep(10)
        else: return
    path=BASE+("/generation/" if rec["kind"]=="gen" else "/edit/")+rec["id"]
    for _ in range(150):
        time.sleep(10)
        try: r=req("GET",path)
        except Exception as e: log("poll-err",n,repr(e)[:200]); continue
        st=r["task_info"]["status"]
        if st=="completed":
            for k in range(6):
                try:
                    rr=urllib.request.Request(r["images"][0],headers={"User-Agent":"Mozilla/5.0"}); open(png,"wb").write(urllib.request.urlopen(rr,timeout=120).read()); break
                except Exception as e: log("dl-err",n,repr(e)[:200]); time.sleep(6)
            rec["status"]="done"; save(n,rec); log("done",n); return
        if st=="failed": rec["status"]="failed"; rec["err"]=r.get("error"); save(n,rec); log("failed",n,r.get("error")); return
    log("timeout",n)
only=sys.argv[2:] or list(A); ths=[]
for n in only:
    th=threading.Thread(target=run,args=(n,)); th.start(); ths.append(th); time.sleep(2)
    while sum(t.is_alive() for t in ths)>=6: time.sleep(2)
for t in ths: t.join()
open(os.path.join(OUT,"_DONE"),"w").write(time.ctime()); log("ALL DONE")

import sys, os, json, glob, re, io, base64, importlib, time
sys.path.insert(0, os.getcwd())
t=time.time()
import toon
print("import toon", round(time.time()-t,1),"s")
roots=sorted(re.sub(r"sprites\.py$","",os.path.basename(p)) for p in glob.glob("*sprites.py") if not p.endswith("posessprites.py"))
poses=sorted(re.sub(r"posessprites\.py$","",os.path.basename(p)) for p in glob.glob("*posessprites.py"))
hyb=sorted(re.sub(r"sprites\.py$","",os.path.basename(p)) for p in glob.glob("hyb2/*sprites.py"))
print("walk modules at root:",len(roots),roots)
print("pose modules at root:",len(poses),poses)
print("hyb2 walk:",hyb)
allnames=sorted(set(roots)|set(poses)|set(hyb)|set(toon.GAIT)|set(toon.PAINTED_HYBRIDS)|set(toon.ANIMALS))
rows={}
for n in allnames:
    r={}
    r["walk_root"]=n in roots; r["pose_root"]=n in poses; r["walk_hyb2"]=n in hyb
    r["GAIT"]=n in toon.GAIT; r["FEET"]=n in toon.FEET; r["ANIMALS"]=n in toon.ANIMALS
    sp=toon._sprite_set(n) if (n in roots or n in toon.GAIT or n in toon.ANIMALS) else None
    r["loads"]=bool(sp); r["nframes"]=len(sp["frames"]) if sp else 0
    if sp: r["frame_size"]=list(sp["frames"][0].size); r["WIDTH"]=sp["width"]
    ps=toon._pose_set(n) if n in poses else None
    r["poses"]=sorted(ps) if ps else []
    r["air"]={k:v[1] for k,v in ps.items()} if ps else {}
    r["painted_hybrid"]=n in toon.PAINTED_HYBRIDS
    rows[n]=r
json.dump(rows,open("../audit1.json","w"),indent=1)
print(len(rows))
for n,r in rows.items():
    print(f"{n:15s} walkR={int(r['walk_root'])} poseR={int(r['pose_root'])} hyb2={int(r['walk_hyb2'])} GAIT={int(r['GAIT'])} FEET={int(r['FEET'])} ANIM={int(r['ANIMALS'])} loads={int(r['loads'])} nf={r['nframes']} poses={','.join(r['poses'])}")

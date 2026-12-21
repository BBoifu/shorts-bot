"""P3.2 foreground overlap: selective by place, fixed front/behind rows, motion-driven lean, still when still, capped height (faces/upper anatomy never covered), no popping, off in close-ups."""
import os,sys,pathlib,math
os.environ["DRY_RUN"]="1"; HERE=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(HERE)); os.chdir(HERE)
import numpy as np, toon
from PIL import Image
ok=True
def check(n,c):
    global ok; print(("PASS " if c else "FAIL ")+n); ok&=bool(c)
def kind(pl): return toon._fgo_set(toon.World(pl,3,{}))["kind"]
check("grass world -> grass tufts",kind("open grasslands")=="grass" and kind("a haunted swamp")=="grass" and kind("a dark forest")=="grass")
check("rocky/desert world -> rubble",kind("a land of active volcanoes")=="rock" and kind("Mars")=="rock")
check("snow, ice, deep water, space, open sky, cave: nothing placed (selective)",all(kind(p) is None for p in ("Antarctica","a snowy forest","the deep ocean","the edge of a black hole","the clouds of Venus","a deep cave")))
w=toon.World("open grasslands",3,{})
tf=toon._fgo_set(w)["tufts"]
feet=toon.GROUND+20
check("front row stands in front of the foot line, behind row behind it (fixed per tuft)",all((t["row"]=="f")==(True) and toon.GROUND+toon.FGO["front_base"]>feet or t["row"]=="b" and toon.GROUND+toon.FGO["back_base"]<feet for t in tf))
def setbox(x0,x1,y0,y1):
    toon._BOXES.clear(); toon._BOXES.append([x0,y0,x1,y1])
def reset(): 
    for a in ("_fgo",): 
        if hasattr(w,a): delattr(w,a)
    for t_ in tf: t_["bend"]=0.0
# --- still creature: nothing moves
reset(); toon._CLOSEUP[0]=False; toon.REACT.update(t=-99.0,power=0.0)
setbox(300,700,1000,1400)
imgs=[]
for i in range(30):
    im=Image.new("RGB",(toon.W,toon.H),(90,120,80)); toon._fgo_draw(w,im,500.0,i/30,"b"); toon._fgo_draw(w,im,500.0,i/30,"f"); imgs.append(np.asarray(im).astype(int))
check("creature and camera still: tufts draw identically every frame (stillness preserved)",max(np.abs(imgs[k]-imgs[0]).max() for k in range(1,30))==0)
check("..and something is actually drawn (the tufts exist)",np.abs(imgs[0]-np.array([90,120,80])).max()>0)
# --- front row never rises above the capped height
im=Image.new("RGB",(toon.W,toon.H),(90,120,80)); reset(); 
setbox(300,700,1000,1400); S=None
toon._fgo_draw(w,im,500.0,0.0,"f"); a=np.asarray(im).astype(int); chg=np.nonzero((np.abs(a-np.array([90,120,80])).sum(axis=2)>0).any(axis=1))[0]
cap=feet-(toon.FGO["rise_frac"]*400)
check("front tufts stay below the cap: rise above the foot line <= 12%% of body height (+34px max); top row %d, foot line %d"%(chg.min(),feet), chg.min()>=feet-toon.FGO["rise_max"]-1)
# --- lean follows real movement, away from the creature, proportional to speed
def lean(speed_px):
    reset(); toon.REACT.update(t=-99.0,power=0.0); setbox(300,700,1000,1400)
    for i in range(40):
        setbox(300,700,1000,1400); toon._fgo_update(w,0.0+i/30*speed_px,i/30)
    # tufts to the right / left of the creature
    cx=500; ms=toon.World.PW
    res={}
    for t_ in tf:
        x=(t_["ox"]-(39/30*speed_px)*t_["k"])%1500-220
        res.setdefault("R" if x>700 and x<900 else "L" if 100<x<300 else "x",[]).append(t_["bend"])
    return res
reset(); setbox(300,700,1000,1400)
for i in range(40): setbox(300,700,1000,1400); toon._fgo_update(w,i/30*200.0,i/30)
sp_fast=w._fgo["speed"]
reset(); setbox(300,700,1000,1400)
for i in range(40): setbox(300,700,1000,1400); toon._fgo_update(w,i/30*50.0,i/30)
sp_slow=w._fgo["speed"]
check("speed measure grows with real ground scroll (%.2f vs %.2f)"%(sp_slow,sp_fast),sp_fast>sp_slow>0.0)
reset(); setbox(300,700,1000,1400)
for i in range(40): setbox(300,700,1000,1400); toon._fgo_update(w,0.0,i/30)
check("no scroll and no body movement: speed settles at 0 and tufts do not lean",w._fgo["speed"]<0.02 and max(abs(t_["bend"]) for t_ in tf)<0.02)
# --- direction: a tuft right of the creature leans +, left leans -
reset(); setbox(300,700,1000,1400)
for i in range(60): setbox(300,700,1000,1400); toon._fgo_update(w,i/30*220.0,i/30)
cam=59/30*220.0
sides=[((t_["ox"]-cam*t_["k"])%1500-220, t_["bend"]) for t_ in tf]
near=[(x,b) for x,b in sides if abs(x-500)<420]
check("tufts near the creature lean away from it (sign of lean = side)",all((b>=-1e-6) if x>=500 else (b<=1e-6) for x,b in near) and any(abs(b)>0.1 for x,b in near))
# --- no popping with a changing box (gait / roar) and camera
reset(); prev=None; worst_b=0; worst_v=0; worst_h=0
for i in range(120):
    h=400+60*math.sin(i*0.5); setbox(300,700,1400-h,1400); S=toon._fgo_update(w,i/30*150.0,i/30)
    bends=[t_["bend"] for t_ in tf]; rise=S["boxh"]
    if prev: worst_b=max(worst_b,max(abs(a-b) for a,b in zip(bends,prev[0]))); worst_v=max(worst_v,abs(S["vis"]-prev[1])); worst_h=max(worst_h,abs(rise-prev[2]))
    prev=(bends,S["vis"],rise)
check("per-frame change is small: lean %.3f, visibility %.3f, height %.1f px"%(worst_b,worst_v,worst_h),worst_b<0.12 and worst_v<0.05 and worst_h<8)
# --- creature leaves the picture: tufts fade, not pop
reset(); vis=[]
for i in range(40):
    if i<10: setbox(300,700,1000,1400)
    else: toon._BOXES.clear()
    vis.append(toon._fgo_update(w,i/30*100.0,i/30)["vis"])
# no box: grounded False only if box is falsy -> 0 target; check smoothness
check("creature leaves: visibility fades smoothly (max step %.2f)"%max(abs(a-b) for a,b in zip(vis,vis[1:])),max(abs(a-b) for a,b in zip(vis,vis[1:]))<0.2)
# --- flyer / close-up / switches
reset(); setbox(300,700,300,600)
im=Image.new("RGB",(toon.W,toon.H),(90,120,80)); toon._fgo_draw(w,im,500.0,0.0,"b"); toon._fgo_draw(w,im,500.0,0.0,"f")
check("a creature in the air (box far above the ground): nothing is drawn",np.abs(np.asarray(im).astype(int)-np.array([90,120,80])).max()==0)
reset(); setbox(300,700,1000,1400); toon._CLOSEUP[0]=True
im=Image.new("RGB",(toon.W,toon.H),(90,120,80)); toon._fgo_draw(w,im,500.0,0.0,"f")
check("close-up: no front tufts (faces stay clear)",np.abs(np.asarray(im).astype(int)-np.array([90,120,80])).max()==0)
toon._CLOSEUP[0]=False
reset(); setbox(300,700,1000,1400); os.environ["NIGHTREEL_NO_FGOVERLAP"]="1"
im=Image.new("RGB",(toon.W,toon.H),(90,120,80)); toon._fgo_draw(w,im,500.0,0.0,"f"); toon._fgo_draw(w,im,500.0,0.0,"b")
check("NIGHTREEL_NO_FGOVERLAP=1 switches it off",np.abs(np.asarray(im).astype(int)-np.array([90,120,80])).max()==0)
del os.environ["NIGHTREEL_NO_FGOVERLAP"]
# --- low creature: rise cap shrinks (head near the ground stays clear)
reset(); setbox(300,900,1330,1400)
for i in range(10): setbox(300,900,1330,1400); S=toon._fgo_update(w,i/30*100.0,i/30)
rise_low=max(toon.FGO["rise_min"],min(toon.FGO["rise_max"],toon.FGO["rise_frac"]*S["boxh"]))
check("a low creature (70 px tall) gets the minimum rise (%.0f px)"%rise_low,rise_low<=9.0)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)

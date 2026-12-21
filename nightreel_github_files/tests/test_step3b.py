"""P3.1 contact shadows: only at real contact points. Planted foot = within 8 px of the ground line, foot sized, a limb continuing upward."""
import os,sys,pathlib
os.environ["DRY_RUN"]="1"; HERE=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(HERE)); os.chdir(HERE)
import numpy as np, toon
from PIL import Image
ok=True
def check(n,c):
    global ok; print(("PASS " if c else "FAIL ")+n); ok&=bool(c)
def run(solid,g=182):
    base=Image.new("RGB",(300,200),(120,160,120)); out=toon._vec_contact_shadows(base,solid,0,0,1.0,1.0,g); return out,int((np.asarray(base).astype(int)!=np.array([120,160,120])).any(axis=2).sum())
def body():
    s=np.zeros((200,300),np.float32); s[100:182,60:80]=1; s[100:182,200:220]=1; s[100:140,60:220]=1; return s
out,px=run(body()); check("two planted legs: two shadows, pixels were painted",len(out)==2 and px>0)
s=body(); s[150:182,60:80]=0
out,_=run(s); check("a lifted leg (32 px up) keeps NO shadow; the planted one does",len(out)==1)
s=body(); s[150:170,60:80]=0; s[150:172,60:80]=1; s[172:182,60:80]=0
out,_=run(s); check("a leg 10 px off the ground gets no shadow",len(out)==1)
s=np.zeros((200,300),np.float32); s[40:100,60:200]=1
out,px=run(s); check("body in the air: nothing drawn",out==[] and px==0)
s=np.zeros((200,300),np.float32); s[140:182,40:260]=1
out,px=run(s); check("a wide belly/body resting on the line is not a foot: no shadow",out==[] and px==0)
s=np.zeros((200,300),np.float32); s[100:182,60:80]=1; s[100:140,60:260]=1; s[170:182,150:170]=1
out,_=run(s); check("a short stub (<24 px) at ground level is not a limb: no shadow for it",len(out)==1)
src=open(HERE/"toon.py").read()
check("the old faint 'lifted' shadow is gone",("wt = 1.0 if gap <= 14 else 0.22" not in src))
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)

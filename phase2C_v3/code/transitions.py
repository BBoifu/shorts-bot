import sys; sys.path.insert(0,'/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/code')
import numpy as np, cv2, json, time
from wolf_rig import *
from run_tests import TESTS,SIZE,OFF,skel,BG
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ROOT_='/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/'
T=dict((n,p) for n,p in TESTS)
KEYS=dict(REST={}, GATHERED=T['T6a_gathered_moderate'], EXTENDED=T['T7_extended_like'],
 LANDING=dict(ty=8,S1=2,S2=-3,S3=-4,NK=6,HD=-4,HT=20,HS=-25,HP=15,FT=-20,FA=-10,FP=8,FHT=22,FHS=-20,FHP=5,FFT=-24,FFS=-16,FFP=0,T1=3,T2=4))
SEGS=[('REST','GATHERED'),('GATHERED','EXTENDED'),('EXTENDED','LANDING'),('LANDING','REST')]
NF=9
def ease(t): return t*t*(3-2*t)
def lerp(a,b,t):
    ks=set(a)|set(b); return {k:(a.get(k,0)*(1-t)+b.get(k,0)*t) for k in ks if k!='front'}
def frames():
    out=[]
    for si,(a,b) in enumerate(SEGS):
        for i in range(NF if si==len(SEGS)-1 else NF-1):
            t=ease(i/(NF-1)); out.append((f'{a[:4]}>{b[:4]} {i}/{NF-1}',lerp(KEYS[a],KEYS[b],t),si))
    return out
def metrics(ms,pose,acc):
    W=fk(pose); a=acc[...,3]>127
    filled=ndi.binary_fill_holes(a); holes=filled&~a; lab,n=ndi.label(holes)
    hole_px=int(holes.sum())
    N=ms[3]; Pd=N.deform(W); det=lambda q:(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,2,0]-q[:,0,0])*(q[:,1,1]-q[:,0,1])
    dr,dp=det(N.P[N.T]),det(Pd[N.T]); flips=int((dr*dp<0).sum()); ratio=np.abs(dp)/np.abs(dr)
    d=np.linalg.norm(Pd[N.T][:,1]-Pd[N.T][:,0],axis=1)/np.linalg.norm(N.P[N.T][:,1]-N.P[N.T][:,0],axis=1)
    ang={b:np.degrees(np.arctan2(*(posed_joint(W,b,'e')-posed_joint(W,b,'s'))[::-1])) for b in ORDER}
    paws={k:posed_joint(W,b,'e') for k,b in (('HN','HP'),('FN','FP'),('HF','FHP'),('FF','FFP'))}
    return dict(area=int(a.sum()),hole_px=hole_px,hole_blobs=int(n),flipped=flips,max_area_ratio=float(ratio.max()),max_edge_stretch=float(d.max()),ang=ang,paws={k:v.tolist() for k,v in paws.items()})
if __name__=='__main__':
    ms=load_meshes(); fr=frames(); recs=[]; tn=[];ts=[]
    t0=time.time()
    for i,(lab,pose,si) in enumerate(fr):
        W=fk(pose); acc=render(ms,W,SIZE,OFF,2,2); n=to_rgb(acc,BG); s=skel((n*0.55).astype(np.uint8),W,pose)
        recs.append(metrics(ms,pose,acc)|dict(label=lab,seg=si))
        Image.fromarray(n).save(ROOT_+f'transitions/frame_{i:02d}_normal.png'); Image.fromarray(s).save(ROOT_+f'transitions/frame_{i:02d}_skeleton.png')
        for im in (n,s): cv2.putText(im,f'{i:02d} {lab}',(8,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)
        tn.append(n); ts.append(s)
    print('render s',round(time.time()-t0,1),'frames',len(fr))
    json.dump(recs,open(ROOT_+'transitions/metrics.json','w'))
    def sheet(tiles,path,cols=6,sc=0.5):
        tiles=[cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA) for t in tiles]; h,w=tiles[0].shape[:2]; rows=(len(tiles)+cols-1)//cols
        S=np.full((rows*h,cols*w,3),18,np.uint8)
        for i,t in enumerate(tiles): S[(i//cols)*h:(i//cols+1)*h,(i%cols)*w:(i%cols+1)*w]=t
        Image.fromarray(S).save(path)
    sheet(tn,ROOT_+'previews/transition_contact_normal.png'); sheet(ts,ROOT_+'previews/transition_contact_skeleton.png')

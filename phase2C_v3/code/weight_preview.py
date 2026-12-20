import sys; sys.path.insert(0,'/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/code')
import numpy as np, cv2
from wolf_rig import *
from PIL import Image
ms=load_meshes(); k=4
cv=np.full((221*k,396*k,3),(30,34,44),np.uint8)
for m in ms:   # draw weight-coloured triangles
    for t in range(len(m.T)):
        w=m.Wt[m.T[t]].mean(0)
        col=np.zeros(3)
        for i,b in enumerate(m.bones): col+=w[i]*np.array(GCOL[B[b][3]])
        tri=(m.P[m.T[t]]*k).astype(np.int32)
        cv2.fillConvexPoly(cv,tri,tuple(int(c) for c in col))
# overlay original linework lightly + bones
art=np.array(Image.open(ROOT+'layers/N_near_body.png').convert('RGBA'))
big=cv2.resize(art,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)
a=(big[...,3:]/255.0)*0.35; cv=(cv*(1-a)+big[...,:3]*a).astype(np.uint8)
W=fk({})
for b in ORDER:
    s=posed_joint(W,b,'s')*k; e=posed_joint(W,b,'e')*k
    cv2.line(cv,tuple(map(int,s)),tuple(map(int,e)),(255,255,255),2)
    cv2.circle(cv,tuple(map(int,s)),6,(255,255,255),2)
names=[('spine/torso','spine'),('head/neck','head'),('tail','tail'),('near hind','nh'),('near fore','nf'),('far hind','fh'),('far fore','ff')]
for i,(n,g) in enumerate(names):
    cv2.rectangle(cv,(10,10+i*26),(30,28+i*26),GCOL[g],-1); cv2.putText(cv,n,(38,26+i*26),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1)
Image.fromarray(cv).save(ROOT+'previews/weights_rest_colour_by_bone_group.png')

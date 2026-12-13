import sys,pickle,os,json; sys.path.insert(0,"/tmp/rr")
import segrig, rigwalk as r, numpy as np
from PIL import Image
from scipy import ndimage as nd
N=24
frames,bb,rig,_,_=pickle.load(open("lion_frames.pkl","rb"))
src=frames[0]; stride,lift=60,24
seg=segrig.build(src,rig)
fr=[src]+[segrig.render(src,rig,i/N,stride,lift,seg) for i in range(N)]
out=[]
for f in fr:
    a=np.asarray(f).copy(); A=a[...,3]; m=A>110
    lab,n=nd.label(m,structure=np.ones((3,3))); sz=nd.sum(m,lab,range(1,n+1)); keep=np.zeros(n+1,bool); keep[1:]=sz>=900
    a[...,3]=np.where(nd.binary_dilation(keep[lab],iterations=3),A,0)
    A2=a[...,3]/255.; a[...,3]=(np.clip((A2-0.12)/0.8,0,1)*255).astype(np.uint8)
    out.append(Image.fromarray(a,"RGBA"))
pickle.dump(out,open("lion_clean24.pkl","wb"))
r.write_sprites("lionwalk",out,1000.0,1.0)
W=out[0].width
offs={"HN":0.5,"HF":0.0,"FN":0.75,"FF":0.25}
feet_all=[]
for i in range(N+1):
    feet=[]
    for lg,rest in rig["legs"].items():
        if i==0: tx,ty=rest[3]; down=1
        else:
            ph=(i-1)/N; far=0.8 if lg[1]=="F" else 1.0
            posed=r.pose_leg(rest,ph+offs[lg],stride*far,lift*far,bend=(1 if lg[0]=="H" else -1),flexk=1.0)
            tx,ty=posed[3]; down=1 if (rest[3][1]-ty)<lift*far*0.18 else 0
        feet.append([round(float((tx-0)/W),4),down,round(float(ty),1)])
    feet_all.append(feet)
json.dump(feet_all,open("lion24_feet.json","w"))
print(feet_all[0],W)

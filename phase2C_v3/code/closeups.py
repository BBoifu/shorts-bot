import sys; sys.path.insert(0,'/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/code')
import numpy as np, cv2, json
from wolf_rig import *
from transitions import frames, ROOT_
from run_tests import SIZE,OFF,BG
from PIL import Image
from scipy import ndimage as ndi
ms=load_meshes(); fr=frames(); recs=json.load(open(ROOT_+'transitions/metrics.json'))
# small-hole metric (enclosed transparent specks, area<80 px at 2x): real tears, not negative space between legs
sm=[]
for i,(lab,pose,si) in enumerate(fr):
    acc=render(ms,fk(pose),SIZE,OFF,2,2); a=acc[...,3]>127; h=ndi.binary_fill_holes(a)&~a; l,n=ndi.label(h)
    sizes=ndi.sum(h,l,range(1,n+1)) if n else []
    sm.append((i,int(sum(1 for s_ in sizes if s_<80)),int(sum(s_ for s_ in sizes if s_<80))))
print('small holes per frame (idx,count,px):',[x for x in sm if x[1]>0])
json.dump(sm,open(ROOT_+'transitions/small_holes.json','w'))
sel=[3,5,7,8,10,13,15,17,19,22]; rows=[]
for i in sel:
    lab,pose,si=fr[i]; W=fk(pose); acc=render(ms,W,SIZE,OFF,4,1); n=to_rgb(acc,BG)
    def crop(c,w=44,h=40):
        x0=int((c[0]-w-OFF[0])*4); y0=int((c[1]-h-OFF[1])*4); x0=max(0,min(x0,n.shape[1]-w*8)); y0=max(0,min(y0,n.shape[0]-h*8))
        return n[y0:y0+h*8,x0:x0+w*8]
    cs=[crop(posed_joint(W,'FT','s')),crop(posed_joint(W,'HT','s')),crop((posed_joint(W,'FT','s')+posed_joint(W,'HT','s'))/2+[0,18]),crop((posed_joint(W,'HP','e')+posed_joint(W,'FP','e'))/2)]
    r=np.concatenate([cv2.resize(c,(352,320)) for c in cs],1); cv2.putText(r,f'{i:02d} {lab}   shoulder | hip | belly | paws',(6,16),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,0),1); rows.append(r)
Image.fromarray(np.concatenate(rows[:5],0)).save(ROOT_+'previews/transition_closeups_A.png'); Image.fromarray(np.concatenate(rows[5:],0)).save(ROOT_+'previews/transition_closeups_B.png')

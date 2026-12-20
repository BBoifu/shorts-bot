"""Rig-time cleanup (v2 art itself untouched): detached specks left in N.
 - alpha<60 detached components: dropped (invisible at rest, would drift visibly in motion)
 - opaque detached fragments lying in far-leg territory: handed to the matching far-leg layer so they move with it."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/'
L=lambda n:np.array(Image.open(R+'layers/'+n).convert('RGBA'))
N=L('N_near_body.png'); Fh=L('Fh_far_hind_with_hidden_extension.png'); Ff=L('Ff_far_fore_with_hidden_extension.png'); U=L('U_flank_underlay.png')
a=N[...,3]>0; lab,n=ndi.label(a,structure=np.ones((3,3))); sz=ndi.sum(a,lab,range(1,n+1)); main=1+int(np.argmax(sz))
dropped=moved_h=moved_f=0
for i in range(1,n+1):
    if i==main: continue
    m=lab==i; ys,xs=np.nonzero(m); cx,cy=xs.mean(),ys.mean(); amax=N[...,3][m].max()
    if amax>=100 and cx<150 and cy>125: tgt=Fh; moved_h+=m.sum()
    elif amax>=100 and 215<cx<275 and cy>140: tgt=Ff; moved_f+=m.sum()
    elif amax<60: tgt=None; dropped+=m.sum()
    else: continue   # visible detached bit elsewhere: leave exactly as painted
    if tgt is not None:
        free=tgt[...,3]==0; mm=m&free; tgt[mm]=N[mm]
        N[mm]=0; continue
    N[m]=0
print('dropped',dropped,'to far hind',moved_h,'to far fore',moved_f)
for n_,x in (('N_near_body.png',N),('Fh.png',Fh),('Ff.png',Ff),('U.png',U)): Image.fromarray(x).save(R+'layers_rig/'+n_)

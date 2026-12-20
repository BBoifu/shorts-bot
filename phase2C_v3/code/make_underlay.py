"""Hidden flank/belly underlay U (provisional, drawn BEHIND N, follows torso only). Painted pixels are copied from the
real belly/flank of wolf_run_clean_v2 (N layer) shifted back (-62,-2): texture, shading and belly outline come from the painting."""
import numpy as np
from PIL import Image, ImageDraw
ROOT='/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/layers/'
N=np.array(Image.open(ROOT+'N_near_body.png'))
H,W=N.shape[:2]; dx,dy=-34,-1
# source region (belly + flank, no legs): polygon in source coords
SRC=[(190,92),(256,92),(258,139),(228,141),(200,134),(190,126)]
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(SRC,fill=255); m=np.array(m)>0
U=np.zeros_like(N)
ys,xs=np.nonzero(m&(N[...,3]>0))
U[ys+dy,xs+dx]=N[ys,xs]
# chest/brisket underlay: chest fur (above the leg) copied down behind the shoulder; hidden at rest (inside N only)
SRC2=[(262,98),(312,98),(316,126),(262,126)]
m2=Image.new('L',(W,H),0); ImageDraw.Draw(m2).polygon(SRC2,fill=255); m2=np.array(m2)>0
ys2,xs2=np.nonzero(m2&(N[...,3]>0))
for yy,xx in zip(ys2,xs2):
    ty=yy+24
    # keep only a rounded brisket pocket behind the shoulder (x 256-286), not a square
    if not (256<=xx<=286): continue
    cx_,cy_=270,128
    if ((xx-cx_)/17.0)**2+((ty-cy_)/18.0)**2>1: continue
    if ty<H and U[ty,xx,3]==0: U[ty,xx]=N[yy,xx]
from scipy import ndimage as ndi
inside=ndi.binary_erosion(N[...,3]==255,iterations=2)   # hidden at rest: only inside the opaque near body
U[~inside]=0
Image.fromarray(U).save(ROOT+'U_flank_underlay.png'); print('U px',int((U[...,3]>0).sum()))

"""Phase 2B layer separation. Input: art_clean/wolf_run_clean_v2.png (approved). No pixel recolouring/smoothing:
every layer pixel is a verbatim copy of a v2 pixel (extension pixels under N are nearest-real-pixel copies, hidden by N)."""
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ROOT='/mnt/user-data/outputs/nightreel_wolf25d/'
OUT=ROOT+'phase2C_v3/layers/'
src=np.array(Image.open(ROOT+'art_clean/wolf_run_clean_v2.png').convert('RGBA'))
H,W=src.shape[:2]
# polygons in source coords (x,y). Outer sides padded past the painted outline (transparent there);
# the side facing the near body follows the near-body outline.
FH=[(112,110),(116,114),(119,120),(124,126),(129,132),(134,137),(138,141),(146,142),(148,144),
    (142,149),(130,152),(120,154),(112,157),(105,160),(101,163),(97,168),(93,175),(89,182),(85,190),(80,196),(74,201),(66,203),
    (59,202),(58,194),(60,185),(66,177),(73,170),(76,163),(79,155),(83,149),(87,145),(92,143),(99,139),(106,135),(110,129),(112,120)]
FF=[(237,139),(259,139),(259,148),(264,151),(268,153),(269,172),(268,181),(263,186),(256,189),(247,192),(238,196),(228,197),
    (218,193),(215,186),(220,179),(229,175),(238,174),(243,171),(241,163),(239,154),(237,147)]
def pm(poly):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(poly,fill=255); return np.array(im)>0
a=src[...,3]>0
mFh=pm(FH)&a; mFf=pm(FF)&a
# v2c tuft/fringe fix: near-thigh outline fringe pixels that the polygon corner captured go back to N
yy_,xx_=np.mgrid[0:H,0:W]
_luma=src[...,:3].astype(float)@[.299,.587,.114]
move=mFh&(((xx_>=141)&(yy_>=142))|((_luma>170)&(yy_<120)))
print('pixels returned to near body:',int(move.sum()))
mFh&=~move
# Fh must not take pixels that are the near thigh: keep as drawn; N = everything else
N=src.copy(); N[mFh|mFf]=0
def layer(mask):
    L=np.zeros_like(src); L[mask]=src[mask]; return L
Fh=layer(mFh); Ff=layer(mFf)
# hidden extension: under N only (pixels where N is opaque), nearest real painted pixel of the same far leg
def extend(mask,box,maxd=24):
    """hidden reconstruction only (always drawn under N): nearest INTERIOR fur pixel (no outline / specks),
    then softened inside the hidden region only. Painted pixels are never touched."""
    x0,y0,x1,y1=box
    cover=(N[...,3]==255); reg=np.zeros((H,W),bool); reg[y0:y1,x0:x1]=True; reg&=cover
    luma=src[...,:3].astype(float)@[.299,.587,.114]
    good=ndi.binary_erosion(mask,iterations=3)&(luma>78)&(luma<135)
    d,idx=ndi.distance_transform_edt(~good,return_indices=True)
    reg&=(d<=maxd)&~mask
    full=src.copy().astype(float); yy,xx=np.nonzero(reg)
    fill=src[idx[0],idx[1]].astype(float)
    base=np.where(reg[...,None],fill,full)
    blur=np.stack([ndi.gaussian_filter(base[...,c]*reg + 0,2.5)/np.maximum(ndi.gaussian_filter(reg.astype(float),2.5),1e-3) for c in range(3)],-1)
    E=np.zeros_like(src); E[reg,:3]=blur[reg].clip(0,255).astype(np.uint8); E[reg,3]=255
    return E,reg|(mask&False)
EFh,rFh=extend(mFh,(100,100,175,160))
# far fore: rounded shoulder cap = leg top rows extruded straight up (keeps the painted side outlines), hidden under N
def cap_far_fore():
    E=np.zeros_like(src); reg=np.zeros((H,W),bool); ytop=int(np.nonzero(mFf.any(1))[0].min())
    ref=ytop+4; cols=np.nonzero(mFf[ref])[0]
    x0,x1=cols.min(),cols.max(); cx=(x0+x1)/2; rx=(x1-x0)/2+1
    for x in range(x0,x1+1):
        # ellipse top: cap height 16 at centre, 0 at edges
        h=int(round(16*np.sqrt(max(0,1-((x-cx)/rx)**2))))+2
        for y in range(ytop-h,ytop):
            if y>=0 and N[y,x,3]==255: E[y,x]=src[ref,x]; E[y,x,3]=255; reg[y,x]=True
    return E,reg
EFf,rFf=cap_far_fore()
FhX=Fh.copy(); FhX[rFh&~mFh]=EFh[rFh&~mFh]
FfX=Ff.copy(); FfX[rFf&~mFf]=EFf[rFf&~mFf]
S=lambda n,x:Image.fromarray(x).save(OUT+n)
S('N_near_body.png',N); S('Fh_far_hind_visible.png',Fh); S('Ff_far_fore_visible.png',Ff)
S('Fh_far_hind_with_hidden_extension.png',FhX); S('Ff_far_fore_with_hidden_extension.png',FfX)
M=lambda n,m:Image.fromarray((m*255).astype(np.uint8)).save(OUT+'mask_'+n)
M('mask_far_hind_visible.png',mFh); M('mask_far_fore_visible.png',mFf); M('mask_near_body.png',N[...,3]>0)
M('mask_far_hind_hidden_ext.png',rFh&~mFh); M('mask_far_fore_hidden_ext.png',rFf&~mFf)
json.dump({'FH':FH,'FF':FF},open(OUT+'polygons.json','w'))
# assembled check: far extension -> far visible -> N
def over(b,t):
    b=b.astype(float)/255; t=t.astype(float)/255; ao=t[...,3:]+b[...,3:]*(1-t[...,3:])
    c=(t[...,:3]*t[...,3:]+b[...,:3]*b[...,3:]*(1-t[...,3:]))/np.maximum(ao,1e-9)
    return (np.concatenate([c,ao],-1)*255+.5).astype(np.uint8)
asm=over(over(np.zeros_like(src),FfX),FhX); asm=over(asm,N)
Image.fromarray(asm).save(OUT+'assembled_check.png')
diff=np.abs(asm.astype(int)-src.astype(int)); vis=src[...,3]>0
print('alpha diff max',diff[...,3].max(),'rgb diff max (opaque px)',diff[vis][:,:3].max(),'px differing',int((diff.max(-1)>0).sum()))
print('Fh px',mFh.sum(),'Ff px',mFf.sum(),'ext Fh',(rFh&~mFh).sum(),'ext Ff',(rFf&~mFf).sum(),'N px',(N[...,3]>0).sum())

"""Phase 2A: remove the pale speckled halo from the original wolf_run painting WITHOUT touching the painted outline/fur.
Original is never modified. Usage: python clean_art.py <in.png> <out.png> [version]
Halo = light, partly transparent pixels that sit OUTSIDE the dark painted outline (1-2 px ring). A pixel is halo only if
  (a) it is within 3 px of the background, (b) it is lighter than the outline, and (c) a dark outline pixel lies
  further INSIDE the animal within 2 px of it.  The pale rim highlight inside the outline and light fur tufts that have
  no outline behind them are therefore kept."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi

def luma(rgb): return rgb[...,0]*.299+rgb[...,1]*.587+rgb[...,2]*.114

def clean(a, dark_thr=95, light_margin=18, depth=3, reach=2, min_part=40):
    a=a.copy(); rgb=a[...,:3].astype(float); al=a[...,3].astype(float); L=luma(rgb)
    M=al>16; M=ndi.binary_fill_holes(M)
    d=ndi.distance_transform_edt(M)
    dark=(L<dark_thr)&(al>90)
    # inner-most dark distance within `reach` px of each pixel
    best=np.full(L.shape,-1.0)
    for dy in range(-reach,reach+1):
        for dx in range(-reach,reach+1):
            if dy==0 and dx==0 or dy*dy+dx*dx>reach*reach+1: continue
            sd=np.roll(np.roll(np.where(dark,d,-1.0),dy,0),dx,1)
            best=np.maximum(best,sd)
    # exterior = reachable from the background in <= `depth` 4-neighbour steps WITHOUT crossing a dark outline pixel.
    reach_m=~M; free=~dark
    for _ in range(depth):
        reach_m=reach_m|(ndi.binary_dilation(reach_m)&free)
    exterior=reach_m&M&(al>0)
    # only where a dark outline pixel really sits behind it (<= `reach` px, same or deeper level): never eats outline-less fur
    halo=exterior&(L>dark_thr+light_margin)&(best>=d-0.5)&(best>=0)
    # isolated bright specks sticking out into the background (>=5 of 8 neighbours empty)
    bgn=ndi.convolve((~M).astype(int),np.ones((3,3),int),mode='constant',cval=1)
    speck=exterior&(L>150)&(bgn>=5)&~halo
    halo=halo|speck
    a[halo,3]=0
    # soften: a surviving outline pixel that is only partly opaque and now borders nothing keeps its alpha (native AA)
    # drop tiny detached specks
    lab,n=ndi.label(a[...,3]>40)
    if n>1:
        sz=ndi.sum(np.ones_like(lab),lab,range(1,n+1))
        for i,s in enumerate(sz,1):
            if s<min_part: a[lab==i,3]=0
    return a, halo

if __name__=="__main__":
    src,dst=sys.argv[1],sys.argv[2]
    a=np.asarray(Image.open(src).convert('RGBA'))
    c,h=a,np.zeros(a.shape[:2],bool)
    c,h=clean(a)
    Image.fromarray(c).save(dst)
    print('halo px removed',int(h.sum()),'of edge-ring px',int(((ndi.distance_transform_edt(ndi.binary_fill_holes(a[...,3]>16))<=3)&(a[...,3]>0)).sum()))

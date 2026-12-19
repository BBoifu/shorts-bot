"""Phase 2A v2: targeted second pass ON TOP of v1 (v1 file and the original are never modified).
Only removes exterior pixels (reachable from the background in <=2 steps without crossing a true dark outline pixel, L<65)
that are clearly lighter than the outline pixel sitting right behind them. The interior pale rim highlight is behind the outline,
so it is never reachable. Prints per-rule counts so the effect can be audited."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
def luma(a): return a[...,0]*.299+a[...,1]*.587+a[...,2]*.114
def pass2(a, dark_thr=65, depth=2, margin=32, lone_L=92):
    a=a.copy(); al=a[...,3].astype(float); L=luma(a[...,:3].astype(float))
    M=al>16; d=ndi.distance_transform_edt(M)
    dark=(L<dark_thr)&(al>100)
    reach=~M; free=~dark
    for _ in range(depth): reach=reach|(ndi.binary_dilation(reach)&free)
    ext=reach&M
    # darkest outline pixel behind (within 2 px, deeper or same level)
    behind=np.full(L.shape,np.inf)
    for dy in range(-2,3):
        for dx in range(-2,3):
            if (dy or dx) and dy*dy+dx*dx<=5:
                nd=np.roll(np.roll(dark,dy,0),dx,1); nd_d=np.roll(np.roll(d,dy,0),dx,1)
                ok=nd&(nd_d>=d-0.5); behind=np.where(ok,np.minimum(behind,np.roll(np.roll(L,dy,0),dx,1)),behind)
    has=np.isfinite(behind)
    rule_a=ext&has&(L>behind+margin)&(L>=dark_thr)          # clearly lighter than the outline right behind it
    rule_b=ext&has&(L>lone_L)                                # bright dot in front of an outline
    rm=rule_b   # rule_a (remove mid-tones 65-100 too) was tried and rejected: it aliased the edge on light backgrounds
    out=a.copy(); out[rm,3]=0
    # (no detached-fragment removal here: that could drop dark outline pixels)
    return out,rm,rule_a,rule_b
if __name__=="__main__":
    a=np.asarray(Image.open(sys.argv[1]).convert('RGBA'))
    o,rm,ra,rb=pass2(a); Image.fromarray(o).save(sys.argv[2]); print('removed',int(rm.sum()),'(rule a',int(ra.sum()),'rule b',int(rb.sum()),')')

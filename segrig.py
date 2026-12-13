"""Cut-out (segment) rig: shin and paw of every leg are separate rigid pieces turned about their own joints; the body keeps the thigh. No stretching of the painting."""
import math, numpy as np
from PIL import Image, ImageFilter
import scipy.ndimage as ndi
import rigwalk as r

def _cap(P, a, b, rad):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; L2=float((ab**2).sum())
    ap=P-a; t=np.clip((ap@ab)/L2,0,1)
    cl=a+t[...,None]*ab; d=np.hypot(*(P-cl).transpose(2,0,1))
    return d/ rad, t

def build(src, rig, ext_up=14, ext_tip=20, feather=7):
    """-> body_alpha_mask info and pieces (per leg: shin RGBA, paw RGBA, rest joints)"""
    H,W=src.height,src.width
    arr=np.asarray(src).astype(np.float32); A=arr[...,3]/255.0
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); P=np.dstack([xx,yy])
    wd=rig["width"]
    claims={}   # (leg,piece) -> score map (lower = closer)
    for lg,rest in rig["legs"].items():
        k,h,t,_=rest[0],rest[1],rest[2],rest[3]
        # shin: knee -> hock, extended a little above the knee so the joint overlaps the thigh
        kn=np.array(rest[1],float); hk=np.array(rest[2],float); ut=(kn-np.array(rest[0],float)); ut/=np.hypot(*ut)
        a=kn-ut*ext_up
        ds,ts=_cap(P,a,hk,wd[1]*1.9)
        # paw: hock -> toe, extended past the toe
        to=np.array(rest[3],float); dv=to-hk; dv/=np.hypot(*dv)
        dp,tp=_cap(P,hk-dv*3,to+dv*ext_tip,wd[2]*2.4)
        claims[(lg,"shin")]=ds; claims[(lg,"paw")]=dp
    keys=list(claims); stack=np.stack([claims[k] for k in keys])   # K,H,W
    best=stack.argmin(0); bestv=stack.min(0)
    inside=(bestv<=1.0)&(A>0.02)
    pieces={}
    for i,k in enumerate(keys):
        m=(best==i)&inside
        pieces[k]=m
    return pieces, A

def render(src, rig, phase, stride, lift, seg=None, far=(0.8,0.8)):
    H,W=src.height,src.width
    pieces,A=seg if seg else build(src,rig)
    arr=np.asarray(src).copy(); wd=rig['width']
    offs={"HN":0.5,"HF":0.0,"FN":0.75,"FF":0.25}
    # body: remove shin+paw pixels
    removed=np.zeros((H,W),bool)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for (lg,pc),m in pieces.items():
        rest=rig["legs"][lg]
        if pc=="shin":
            kn=np.array(rest[1],float); ut=kn-np.array(rest[0],float); ut/=np.hypot(*ut)
            rk=wd[1]*1.15
            below=(((xx-kn[0])*ut[0]+(yy-kn[1])*ut[1])>0)&(np.hypot(xx-kn[0],yy-kn[1])>rk)      # the knee stays a rounded cap on the thigh
        else:
            hk=np.array(rest[2],float); dv=np.array(rest[3],float)-hk; dv/=np.hypot(*dv)
            below=((xx-hk[0])*dv[0]+(yy-hk[1])*dv[1])>-2
        removed|=(m&below)
    body=arr.copy(); body[...,3]=np.where(removed,0,body[...,3])
    # patch the thigh: where the shin was cut away right under the knee, fill the notch with the thigh's own nearest colour so no bite shows when the leg swings away
    near_knee=np.zeros((H,W),bool)
    for lg_,rest_ in rig["legs"].items():
        near_knee|=np.hypot(xx-rest_[1][0],yy-rest_[1][1])<wd[1]*2.4
    hole=removed&near_knee&(body[...,3]<128)
    solid_=body[...,3]>=200
    if hole.any() and solid_.any():
        _,(iy,ix)=ndi.distance_transform_edt(~solid_,return_indices=True)
        fill=body[iy,ix].copy(); fill[...,3]=255
        body=np.where(hole[...,None],fill,body)
    body=Image.fromarray(body,"RGBA")
    far_layers=[]; near_layers=[]
    for lg,rest in rig["legs"].items():
        amp=(far[0] if lg[0]=="H" else far[1]) if lg[1]=="F" else 1.0
        posed=r.pose_leg(rest,phase+offs[lg],stride*amp,lift*amp,bend=(1 if lg[0]=="H" else -1),flexk=rig.get('flex',1.0))
        for piece,(j0,j1) in (("shin",(1,2)),("paw",(2,3))):
            m=pieces[(lg,piece)]
            if not m.any(): continue
            soft=ndi.gaussian_filter(m.astype(np.float32),1.0)
            soft=np.where(m,np.maximum(soft,0.85),soft*0.6)
            a=arr.copy().astype(np.float32); a[...,3]=a[...,3]*soft
            # fade in at the top of the shin so it blends into the thigh
            if piece=="shin":
                kn=np.array(rest[1],float); ut=kn-np.array(rest[0],float); ut/=np.hypot(*ut)
                yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
                s_=((xx-kn[0])*ut[0]+(yy-kn[1])*ut[1])      # >0 below the knee line? ut points hip->knee, so s_>0 is toward the foot
                dk=np.hypot(xx-kn[0],yy-kn[1]); rk=wd[1]*1.15
                a[...,3]*=np.clip((dk-rk*0.55)/(rk*0.5),0,1)
            img=Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
            p0=np.array(rest[j0],float); p1=np.array(rest[j1],float)
            q0=np.array(posed[j0],float); q1=np.array(posed[j1],float)
            ang=math.atan2(*(q1-q0)[::-1])-math.atan2(*(p1-p0)[::-1])
            c,s=math.cos(ang),math.sin(ang)
            # output pixel o takes source at R^-1 (o - q0) + p0
            Rinv=np.array([[c,s],[-s,c]])
            M=Rinv; off=p0-Rinv@q0
            img=img.transform((W,H),Image.AFFINE,(M[0,0],M[0,1],off[0],M[1,0],M[1,1],off[1]),resample=Image.BICUBIC)
            (far_layers if lg[1]=="F" else near_layers).append((img,piece))
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    for img,_ in far_layers: out.alpha_composite(img)
    # body: thigh warp by bone 0 only is skipped here (the thigh stays), the knee joint is covered by the pieces
    out.alpha_composite(body)
    for img,_ in near_layers: out.alpha_composite(img)
    return out

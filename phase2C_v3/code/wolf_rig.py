"""Phase 2C rig (RECONSTRUCTION, v1). Hidden skeleton -> linear-blend skinning of fixed rest triangle meshes
over the approved Phase-2B layers (N, Fh, Ff). Rest coordinates = wolf_run_clean_v2 pixel coordinates (396x221).
Angles: degrees, relative to parent, positive = clockwise on screen (y down)."""
import numpy as np, cv2
from PIL import Image
ROOT='/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/'
J=dict(root2=(125,92),mid=(200,92),spine=(262,96),neck0=(280,92),neck1=(322,62),head1=(392,76),
 tail0=(115,72),tail1=(60,91),tail2=(5,100),
 hip=(148,106),knee=(170,148),hock=(177,184),toeH=(214,208),
 sho=(268,116),elb=(286,146),wri=(330,174),toeF=(364,196),
 scap=(258,98),hipA=(146,92),fhip=(138,130),fknee=(102,148),fhock=(84,170),ftoeH=(68,192),
 fsho=(255,118),felb=(255,146),fwri=(259,172),ftoeF=(228,186))
# bone: (parent, start joint (pivot), end joint, group)
B=dict(S1=(None,'root2','mid','spine'),S2=('S1','mid','spine','spine'),S3=('S2','spine','neck0','spine'),
 NK=('S3','neck0','neck1','head'),HD=('NK','neck1','head1','head'),
 T1=('S1','tail0','tail1','tail'),T2=('T1','tail1','tail2','tail'),
 HT=('S1','hip','knee','nh'),HS=('HT','knee','hock','nh'),HP=('HS','hock','toeH','nh'),
 FT=('S3','sho','elb','nf'),FA=('FT','elb','wri','nf'),FP=('FA','wri','toeF','nf'),
 FHT=('S1','fhip','fknee','fh'),FHS=('FHT','fknee','fhock','fh'),FHP=('FHS','fhock','ftoeH','fh'),
 FFT=('S3','fsho','felb','ff'),FFS=('FFT','felb','fwri','ff'),FFP=('FFS','fwri','ftoeF','ff'))
B['SC']=('S3','sho','scap','spine'); B['HA']=('S1','hip','hipA','spine')   # driven assist bones (shoulder / hip blend)
ORDER=list(B)  # parents before children
GCOL=dict(spine=(255,215,0),head=(255,80,200),tail=(255,140,0),nh=(60,150,255),nf=(0,230,255),fh=(255,90,90),ff=(255,150,120))
def rot(t):
    c,s=np.cos(np.radians(t)),np.sin(np.radians(t)); return np.array([[c,-s],[s,c]])
ASSIST=0.45
def fk(pose):
    """returns dict bone-> 2x3 affine (rest->posed). pose: bone->deg, plus 'tx','ty' root translation"""
    pose=dict(pose); pose.setdefault("SC",ASSIST*pose.get("FT",0)); pose.setdefault("HA",ASSIST*pose.get("HT",0))
    W={"_front":pose.get("front","nf")}
    for b in ORDER:
        par,s,e,g=B[b]; p=np.array(J[s],float); R=rot(pose.get(b,0.0))
        L=np.zeros((2,3)); L[:,:2]=R; L[:,2]=p-R@p          # rotate about pivot
        Pm=np.eye(3) if par is None else np.vstack([W[par],[0,0,1]])
        M=np.vstack([L,[0,0,1]]); W[b]=(Pm@M)[:2]
        if par is None: W[b][:,2]+=[pose.get('tx',0),pose.get('ty',0)]
    return W
def posed_joint(W,b,which):
    j=np.array(J[B[b][1 if which=='s' else 2]],float); return W[b][:,:2]@j+W[b][:,2]
# ---------------- weights
def seg_dist(P,a,b):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; t=((P-a)@ab)/(ab@ab); tc=np.clip(t,0,1)
    d=np.linalg.norm(P-(a+tc[:,None]*ab),axis=1); return d,t
# core radius (full influence), per bone ; back radius reduces influence behind the pivot of leg bones
CORE=dict(SC=14,HA=14,S1=26,S2=26,S3=26,NK=18,HD=22,T1=12,T2=10,HT=12,HS=9,HP=8,FT=11,FA=9,FP=8,FHT=11,FHS=8,FHP=7,FFT=9,FFS=7,FFP=7)
BASE=dict(SC=0,HA=0,S1=0,S2=0,S3=0,NK=0,HD=0,T1=0,T2=0,HT=0,HS=0,HP=0,FT=0,FA=0,FP=0,FHT=0,FHS=0,FHP=0,FFT=0,FFS=0,FFP=0)
def weights(P,bones,pw=3.0,soft=3.0,rear=None,gates=None):
    rear=rear or {}; gates=gates or {}
    Wt=np.zeros((len(P),len(bones)))
    for k,b in enumerate(bones):
        d,t=seg_dist(P,J[B[b][1]],J[B[b][2]])
        de=np.maximum(d-CORE[b],0)
        if b in rear: de=de+np.where(t<0,rear[b]*np.clip(-t*3,0,1),0)   # extra penalty behind pivot (hip/shoulder caps)
        Wt[:,k]=1.0/(de+soft)**pw
        if b in gates: Wt[:,k]*=gates[b](P)
    return Wt/Wt.sum(1,keepdims=True)
N_BONES=['S1','S2','S3','NK','HD','T1','T2','HT','HS','HP','FT','FA','FP','SC','HA']
U_BONES=['S1','S2','S3']
FH_BONES=['S1','FHT','FHS','FHP']; FF_BONES=['S3','FFT','FFS','FFP']
REAR=dict(HT=40,FT=30,FHT=30,FFT=25)
# ---------------- mesh
from matplotlib.path import Path as _Path
from scipy import ndimage as _ndi
def zone_gate(poly,band):
    '''1 inside polygon (rest coords), smooth falloff to 0 over `band` px outside: confines a leg's influence to the leg'''
    Wd,Hd=420,260; yy,xx=np.mgrid[0:Hd,0:Wd]
    inside=_Path(poly).contains_points(np.c_[xx.ravel(),yy.ravel()]).reshape(Hd,Wd)
    d=_ndi.distance_transform_edt(~inside); g=np.clip(1-d/band,0,1); g=g*g*(3-2*g)
    def f(P):
        return _ndi.map_coordinates(g,[np.clip(P[:,1],0,Hd-1),np.clip(P[:,0],0,Wd-1)],order=1)
    return f
SMOOTH_N=8
ZF=[(258,110),(296,116),(306,128),(396,215),(396,222),(262,222),(258,150)]
ZH=[(118,126),(160,122),(190,124),(194,136),(206,160),(226,205),(226,222),(100,222),(100,112)]
GATE_BAND=dict(F=26,H=26)
def n_gates():
    gf=zone_gate(ZF,GATE_BAND['F']); gh=zone_gate(ZH,GATE_BAND['H'])
    return dict(FT=gf,FA=gf,FP=gf,SC=zone_gate(ZF[:3]+[(306,100),(258,100)],14),HT=gh,HS=gh,HP=gh,HA=zone_gate([(118,92),(190,92),(194,130),(118,130)],14))
class Mesh:
    def __init__(s,img,bones,step=5,leg_groups=('nh','nf','fh','ff'),pw=3.0,rear=None,gates=None,smooth_iters=0):
        s.img=img; s.bones=bones; a=img[...,3]
        H,W=a.shape; xs=np.arange(0,W+step,step); ys=np.arange(0,H+step,step)
        gx,gy=np.meshgrid(xs,ys); s.nx,s.ny=len(xs),len(ys)
        P=np.stack([gx.ravel(),gy.ravel()],1).astype(float)
        tris=[];
        for j in range(s.ny-1):
            for i in range(s.nx-1):
                x0,y0=xs[i],ys[j]; blk=a[max(y0-1,0):y0+step+1,max(x0-1,0):x0+step+1]
                if blk.size and blk.max()>0:
                    v=lambda ii,jj:jj*s.nx+ii
                    tris+= [(v(i,j),v(i+1,j),v(i,j+1)),(v(i+1,j),v(i+1,j+1),v(i,j+1))]
        tris=np.array(tris); used=np.unique(tris); remap=-np.ones(len(P),int); remap[used]=np.arange(len(used))
        s.P=P[used]; s.T=remap[tris]; s.Wt=weights(s.P,bones,pw=pw,rear=rear,gates=gates)
        if smooth_iters:
            nv=len(s.P); A=np.zeros((nv,nv),np.float32)
            for t in s.T:
                for a_ in range(3):
                    for b_ in range(3):
                        if a_!=b_: A[t[a_],t[b_]]=1
            A/=np.maximum(A.sum(1,keepdims=True),1)
            for _ in range(smooth_iters): s.Wt=0.5*s.Wt+0.5*(A@s.Wt)
            s.Wt/=s.Wt.sum(1,keepdims=True)
        cen=s.P[s.T].mean(1); wc=s.Wt[s.T].mean(1)
        s.legw=np.array([sum(wc[:,k] for k,b in enumerate(bones) if B[b][3] in leg_groups)]).ravel() if any(B[b][3] in leg_groups for b in bones) else np.zeros(len(cen))
        gw={}
        for g in ('nh','nf','fh','ff'):
            gw[g]=sum(wc[:,k] for k,b in enumerate(bones) if B[b][3]==g) if any(B[b][3]==g for b in bones) else np.zeros(len(cen))
        s.gw=gw; s.gmaps=None; s._wargs=(pw,rear,gates)
        s.legid=np.zeros(len(cen),int)   # 0 body, 1 nh, 2 nf, 3 fh, 4 ff
        for code,g in ((1,'nh'),(2,'nf'),(3,'fh'),(4,'ff')): s.legid[gw[g]>=0.35]=code
        s.drawidx=np.argsort(s.legw,kind='stable')
        pm=img.astype(np.float32); pm[...,:3]*=pm[...,3:]/255.0; s.pm=pm   # premultiplied rest texture
    def build_gmaps(s):
        '''rest-space maps of leg membership (smooth), used to split limbs from body per PIXEL (not per triangle)'''
        pw,rear,gates=s._wargs; Wd,Hd=420,260; yy,xx=np.mgrid[0:Hd,0:Wd]; P=np.c_[xx.ravel(),yy.ravel()].astype(float)
        w=weights(P,s.bones,pw=pw,rear=rear,gates=gates); m={}
        for g in ('nh','nf'):
            idx=[k for k,b in enumerate(s.bones) if B[b][3]==g]
            m[g]=w[:,idx].sum(1).reshape(Hd,Wd).astype(np.float32) if idx else np.zeros((Hd,Wd),np.float32)
        s.gmaps=m
    def deform(s,W):
        out=np.zeros_like(s.P)
        for k,b in enumerate(s.bones):
            out+=s.Wt[:,k:k+1]*(s.P@W[b][:,:2].T+W[b][:,2])
        return out
def _raster(m,T,rest,pos,sub,off,f,Hc,Wc,src,pixfilter=None):
    idx=np.full((Hc,Wc),-1,np.int32)
    for n in sub:
        q=((pos[n]-np.array(off))*f*16).astype(np.int32)
        cv2.fillConvexPoly(idx,q,int(n),lineType=cv2.LINE_8,shift=4)
        cv2.polylines(idx,[q],True,int(n),1,cv2.LINE_8,shift=4)   # grow ~0.5px: no cracks between groups
    ys,xs=np.nonzero(idx>=0)
    if len(ys)==0: return None
    tid=idx[ys,xs]
    Pp=np.concatenate([pos[sub]-np.array(off),np.ones((len(sub),3,1))],2)
    Mx=np.linalg.solve(Pp,rest[sub])
    lut=-np.ones(len(T),int); lut[sub]=np.arange(len(sub)); mm=Mx[lut[tid]]
    wx=(xs+.5)/f; wy=(ys+.5)/f
    sx=wx*mm[:,0,0]+wy*mm[:,1,0]+mm[:,2,0]; sy=wx*mm[:,0,1]+wy*mm[:,1,1]+mm[:,2,1]
    mapx=np.full((Hc,Wc),-1e4,np.float32); mapy=np.full((Hc,Wc),-1e4,np.float32)
    mapx[ys,xs]=sx*f-.5; mapy[ys,xs]=sy*f-.5
    lay=np.clip(cv2.remap(src,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,255)
    if pixfilter is not None:
        fac=np.zeros((Hc,Wc),np.float32); fac[ys,xs]=pixfilter(sx,sy); lay*=fac[...,None]
    return lay
NBANDS=5
def render(meshes,W,size,off,scale=2,SS=2,shades=None,stretch_lim=5.0):
    """meshes ordered back->front. Each mesh drawn as groups (folded triangles first, then leg-weight bands) that are
    alpha-composited, so transparent texels of one group never erase painted pixels of another."""
    f=scale*SS; Wc,Hc=int(size[0]*f),int(size[1]*f)
    acc=np.zeros((Hc,Wc,4),np.float32)
    det=lambda q:(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,2,0]-q[:,0,0])*(q[:,1,1]-q[:,0,1])
    for mi,m in enumerate(meshes):
        Pd=m.deform(W); T=m.T[m.drawidx]; legw=m.legw[m.drawidx]
        rest=m.P[T]; pos=Pd[T]; dr,dp=det(rest),det(pos)
        ratio=np.abs(dp)/np.maximum(np.abs(dr),1e-9); ok=(ratio<stretch_lim**2)&(np.abs(dp)>1e-6); flip=(dr*dp<0)
        src=m.pm if f==1 else cv2.resize(m.pm,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
        lid=m.legid[m.drawidx]; front=W.get('_front','nf')
        if m.gmaps is None and any(B[b_][3] in ('nh','nf') for b_ in m.bones): m.build_gmaps()
        if m.gmaps is not None:
            # per-pixel limb/body split in REST space (smooth contours), overlap resolved by compositing groups
            gwt={g:m.gw[g][m.drawidx] for g in ('nh','nf')}
            def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
            def samp(g,sx,sy):
                return _ndi.map_coordinates(m.gmaps[g],[np.clip(sy,0,259),np.clip(sx,0,419)],order=1,mode='nearest')
            okn=ok&~flip
            def mk(g):
                if g=='body':
                    keyw=1-np.maximum(gwt['nh'],gwt['nf']); pf=None   # body drawn fully underneath; limbs feather over it (no hairline seams)
                else:
                    keyw=gwt[g]; pf=lambda sx,sy,g=g:smooth((samp(g,sx,sy)-0.25)/0.2)
                sub=np.nonzero((okn if g=='body' else ok)&(keyw>=(0.0 if g=='body' else 0.05)))[0]; sub=sub[np.argsort(keyw[sub],kind='stable')]
                return sub,pf
            seq=['body']+(['nh','nf'] if front=='nf' else ['nf','nh'])
            lst=[mk(g) for g in seq]
            for sub,pf in lst:
                if len(sub)==0: continue
                lay=_raster(m,T,rest,pos,sub,off,f,Hc,Wc,src,pf)
                if lay is None: continue
                if shades and shades[mi]!=1.0: lay[...,:3]*=shades[mi]
                a_=lay[...,3:]/255.0; acc=lay+acc*(1-a_)
            continue
        seq=[0]+([1,2] if front=='nf' else [2,1])+[3,4]
        groups=[np.nonzero(ok&flip)[0]]+[np.nonzero(ok&~flip&(lid==c))[0] for c in seq]
        for sub in groups:
            if len(sub)==0: continue
            lay=_raster(m,T,rest,pos,sub,off,f,Hc,Wc,src)
            if lay is None: continue
            if shades and shades[mi]!=1.0: lay[...,:3]*=shades[mi]
            a=lay[...,3:]/255.0; acc=lay+acc*(1-a)
    if SS>1: acc=cv2.resize(acc,(int(size[0]*scale),int(size[1]*scale)),interpolation=cv2.INTER_AREA)
    return acc   # premultiplied RGBA float 0..255
def to_rgb(acc,bg):
    a=acc[...,3:]/255.0; bgc=np.array(bg,float)[None,None,:]
    return np.clip(acc[...,:3]+bgc*(1-a),0,255).astype(np.uint8)
def load_meshes(step=5):
    L=lambda n:np.array(Image.open(ROOT+'layers_rig/'+n).convert('RGBA'))
    N=Mesh(L('N_near_body.png'),N_BONES,step,rear=REAR,gates=n_gates(),smooth_iters=SMOOTH_N)
    Fh=Mesh(L('Fh.png'),FH_BONES,step,rear=REAR,leg_groups=('fh',))
    Ff=Mesh(L('Ff.png'),FF_BONES,step,rear=REAR,leg_groups=('ff',))
    U=Mesh(L('U.png'),U_BONES,step,leg_groups=())
    return [Ff,Fh,U,N]

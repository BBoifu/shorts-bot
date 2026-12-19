import numpy as np, json
from PIL import Image, ImageDraw
ROOT='/mnt/user-data/outputs/nightreel_wolf25d/'
L=lambda n:Image.open(ROOT+'layers/images/'+n).convert('RGBA')
v2=Image.open(ROOT+'art_clean/wolf_run_clean_v2.png').convert('RGBA')
N=L('N_near_body.png'); Fh=L('Fh_far_hind_with_hidden_extension.png'); Ff=L('Ff_far_fore_with_hidden_extension.png')
Fhv=L('Fh_far_hind_visible.png'); Ffv=L('Ff_far_fore_visible.png')
W,H=v2.size
def on(bg,*ims,off=None):
    c=Image.new('RGBA',(W,H),bg)
    for i in ims: c.alpha_composite(i)
    return c
def sc(i,k): return i.resize((i.size[0]*k,i.size[1]*k),Image.LANCZOS if k<0 else Image.NEAREST)
# ---- Preview A
k=3
def asm(bg):
    c=Image.new('RGBA',(W,H),bg)
    for i in (Ff,Fh,N): c.alpha_composite(i)
    return c
def ref(bg):
    c=Image.new('RGBA',(W,H),bg); c.alpha_composite(v2); return c
rows=[]
bgs=[(22,26,34,255),(236,232,222,255)]
sheet=Image.new('RGB',(W*k*2+30,H*k*2+70),(40,40,40)); d=ImageDraw.Draw(sheet)
for r,bg in enumerate(bgs):
    for c,(t,f) in enumerate((('approved CLEANED v2',ref),('ASSEMBLED layers (Ff + Fh + N)',asm))):
        im=sc(f(bg),k).convert('RGB'); sheet.paste(im,(10+c*(W*k+10),30+r*(H*k+10))); d.text((14+c*(W*k+10),12+r*(H*k+10)*0),t,fill=(255,255,255)) if r==0 else None
sheet.save(ROOT+'previews/PreviewA_assembled.png')
# ---- Preview B: exploded
k=3
P=60
cv=Image.new('RGBA',((W+300)*k//1,(H+210)*k//1),(26,30,38,255)); d=ImageDraw.Draw(cv)
def put(im,x,y,label,col):
    big=sc(im,k); cv.alpha_composite(big,(x*k,y*k)); 
    d.rectangle([x*k,y*k,(x+W)*k,(y+H)*k],outline=col,width=1); d.text((x*k+4,y*k+4),label,fill=col)
put(N,150,0,'N  NEAR BODY  (tail, torso, neck, head, NEAR hind leg, NEAR fore leg - one painted piece)',(255,230,120))
put(Fh,0,225-35,'Fh  FAR hind leg (visible + hidden extension under thigh)',(120,200,255))
put(Ff,300,225-35,'Ff  FAR fore leg (visible + hidden extension under chest)',(255,150,150))
# faint ghost of N under far layers? show draw order note
d.text((10,(H+200)*k-30),'Draw order back->front: Ff, Fh, N.  Far legs darkened later at render time (Ff x0.80, Fh x0.90); nothing is recoloured here.',fill=(220,220,220))
cv.convert('RGB').save(ROOT+'previews/PreviewB1_exploded_layers.png')
# ---- Preview B2: zones / joints / overlap handling on N
a=np.array(N)
zones=Image.new('RGBA',(W,H),(0,0,0,0)); zd=ImageDraw.Draw(zones)
def poly(p,col): zd.polygon(p,fill=col)
cols=dict(tail=(255,140,0,150),torso=(90,90,255,110),neck=(0,200,120,150),head=(255,0,160,150),nh=(255,230,0,170),nf=(0,230,255,170))
mask=Image.fromarray(((a[...,3]>0)*255).astype(np.uint8))
def zone(p,col):
    z=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(z).polygon(p,fill=col); z.putalpha(Image.composite(z.getchannel('A'),Image.new('L',(W,H),0),mask)); return z
Z=Image.new('RGBA',(W,H),(0,0,0,0))
Z.alpha_composite(zone([(0,0),(0,H),(118,H),(118,0)],cols['tail']))
Z.alpha_composite(zone([(118,0),(118,H),(300,H),(300,0)],cols['torso']))
Z.alpha_composite(zone([(300,0),(325,0),(325,H),(300,H)],cols['neck']))
Z.alpha_composite(zone([(325,0),(W,0),(W,126),(325,126)],cols['head']))
Z.alpha_composite(zone([(118,113),(190,113),(194,130),(206,160),(226,205),(226,H),(100,H),(100,113)],cols['nh']))
Z.alpha_composite(zone([(255,127),(296,129),(302,135),(W,222),(255,H)],cols['nf']))
base=Image.new('RGBA',(W,H),(26,30,38,255)); base.alpha_composite(Ff); base.alpha_composite(Fh); base.alpha_composite(N); base.alpha_composite(Z)
k=4; big=sc(base,k).convert('RGB'); d=ImageDraw.Draw(big)
def lab(x,y,t,c=(255,255,255)): d.text((x*k,y*k),t,fill=c)
def ring(x,y,r,c): d.ellipse([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],outline=c,width=2)
for (x,y,r,t) in [(148,106,16,'HIP blend zone: thigh<->torso (soft weight ramp, no cut)'),(268,116,16,'SHOULDER blend zone: near foreleg<->chest'),(280,92,14,'NECK base'),(322,62,14,'NECK<->HEAD'),(118,75,14,'TAIL root<->rump')]:
    ring(x,y,r,(255,255,255))
lab(60,2,'orange = TAIL',(255,170,60)); lab(160,4,'blue = TORSO',(150,150,255)); lab(298,2,'green = NECK',(60,230,160)); lab(335,2,'pink = HEAD',(255,100,200))
lab(112,208,'yellow = NEAR hind leg (in N)',(255,235,60)); lab(268,208,'cyan = NEAR fore leg (in N)',(80,235,255))
lab(40,155,'FAR hind (Fh, darker, behind)',(120,200,255)); lab(232,201,'FAR fore (Ff)',(255,150,150))
lab(128,118,'hidden Fh ext. under thigh',(255,255,255)); lab(236,120,'hidden Ff under chest',(255,255,255))
d.text((8*k,(H-8)*k),'Rings = joint/overlap areas: painted pixels stay one continuous piece; softness comes from smooth weights at render time, not from cutting.',fill=(230,230,230))
big.save(ROOT+'previews/PreviewB2_zones_and_joints.png')
# closeups of the two far-leg cut seams, dark+light, assembled vs v2
def cc(box,name,k=8):
    ims=[]
    for bg in bgs:
        for f in (ref,asm): ims.append(sc(f(bg).crop(box),k).convert('RGB'))
    w,h=ims[0].size; s=Image.new('RGB',(w*2+10,h*2+10),(60,60,60))
    for i,im in enumerate(ims): s.paste(im,((i%2)*(w+10),(i//2)*(h+10)))
    s.save(ROOT+'previews/'+name)
cc((95,100,160,160),'PreviewA_closeup_hip_seam_v2_vs_assembled.png',8)
cc((230,125,275,160),'PreviewA_closeup_foreleg_belly_seam_v2_vs_assembled.png',10)

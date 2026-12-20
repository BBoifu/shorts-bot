import sys; sys.path.insert(0,'/mnt/user-data/outputs/nightreel_wolf25d/phase2C_v3/code')
import numpy as np, cv2
from wolf_rig import *
from PIL import Image, ImageDraw
OUT=ROOT+'tests/'
SIZE=(470,300); OFF=(-40,-40); SC=2
BG=(34,40,52)
TESTS=[
 ('T1_rest',{}),
 ('T2_near_hind_swing',dict(HT=-38,HS=55,HP=-25)),
 ('T3_near_fore_swing',dict(FT=-35,FA=75,FP=-20)),
 ('T4_spine_neck_head_tail',dict(S1=4,S2=-7,S3=-6,NK=16,HD=-12,T1=-22,T2=-26)),
 ('T5_far_legs_only',dict(FHT=-45,FHS=55,FHP=-20,FFT=-50,FFS=45,FFP=10)),
 ('T6a_gathered_moderate',dict(ty=-28,S1=-4,S2=8,S3=5,HT=-36,HS=48,HP=-8,FT=18,FA=50,FP=-14,FHT=-60,FHS=-12,FHP=-25,FFT=25,FFS=55,FFP=-30,T1=6,T2=6)),
 ('T6b_gathered_stress',dict(ty=-28,S1=-5,S2=10,S3=6,HT=-50,HS=62,HP=-12,FT=40,FA=72,FP=-25,FHT=-72,FHS=-18,FHP=-30,FFT=30,FFS=70,FFP=-40,T1=8,T2=8)),
 ('T8_combined_spine_and_legs',dict(ty=-14,S1=3,S2=-5,S3=-8,NK=12,HD=-8,T1=-14,T2=-18,HT=22,HS=-12,HP=10,FT=-26,FA=-8,FP=-6,FHT=-30,FHS=30,FHP=-12,FFT=-28,FFS=22,FFP=-10)),
 ('T7_extended_like',dict(ty=-34,S1=3,S2=-6,S3=-3,HT=55,HS=-18,HP=-10,FT=-22,FA=-14,FP=-8,FHT=40,FHS=-10,FHP=-6,FFT=-30,FFS=-20,FFP=-20,T1=4,T2=6)),
]
def rgb(acc): return to_rgb(acc,BG)
def skel(img,W,pose,scale=SC):
    im=Image.fromarray(img).convert('RGB'); d=ImageDraw.Draw(im)
    def P(p): return ((p[0]-OFF[0])*scale,(p[1]-OFF[1])*scale)
    for b in ORDER:
        s=posed_joint(W,b,'s'); e=posed_joint(W,b,'e'); c=GCOL[B[b][3]]
        d.line([P(s),P(e)],fill=c,width=3)
        for q in (s,e):
            x,y=P(q); d.ellipse([x-4,y-4,x+4,y+4],outline=(255,255,255),fill=c)
    return np.array(im)
def run(ms,tag=''):
    tiles=[];tiles_s=[]
    for name,pose in TESTS:
        W=fk(pose); acc=render(ms,W,SIZE,OFF,scale=SC,SS=2)
        n=rgb(acc); s=skel((n*0.55).astype(np.uint8),W,pose)
        for im,t in ((n,name),(s,name+' skeleton')):
            cv2.putText(im,name,(8,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)
        Image.fromarray(n).save(OUT+name+'_normal.png'); Image.fromarray(s).save(OUT+name+'_skeleton.png')
        tiles.append(n); tiles_s.append(s)
    return tiles,tiles_s
def sheet(tiles,path,cols=2):
    h,w=tiles[0].shape[:2]; rows=(len(tiles)+cols-1)//cols
    S=np.full((rows*h,cols*w,3),20,np.uint8)
    for i,t in enumerate(tiles): S[(i//cols)*h:(i//cols+1)*h,(i%cols)*w:(i%cols+1)*w]=t
    Image.fromarray(S).save(path)
if __name__=='__main__':
    ms=load_meshes(); t,s=run(ms)
    sheet(t,ROOT+'previews/deform_tests_normal.png'); sheet(s,ROOT+'previews/deform_tests_skeleton.png')

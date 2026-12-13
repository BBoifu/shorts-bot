import numpy as np, io, base64, json
from PIL import Image
from scipy import ndimage as nd
D="/mnt/user-data/attachments/80a413b5-d967-57f6-8a70-a5e3069303cb/"
def mask_and_cut(path_or_img, boxes, scale):
    im=Image.open(path_or_img).convert("RGB") if isinstance(path_or_img,str) else path_or_img
    a=np.asarray(im).astype(float)
    bg=np.median(np.concatenate([a[:6].reshape(-1,3),a[-6:].reshape(-1,3),a[:,:6].reshape(-1,3)]),0)
    d=np.abs(a-bg).sum(2)
    m=(d>34)&~((a.min(2)>225)&((a.max(2)-a.min(2))<14))
    m=nd.binary_closing(m,iterations=3)
    hl=nd.binary_fill_holes(m)&~m; hlab,hn=nd.label(hl); hs=nd.sum(hl,hlab,range(1,hn+1)); m|=np.isin(hlab,[i+1 for i,v in enumerate(hs) if v<500])
    lab,n=nd.label(m,structure=np.ones((3,3)))
    out=[]
    for (x0,y0,x1,y1) in boxes:
        sub=lab[y0:y1,x0:x1]; ids,cnt=np.unique(sub[sub>0],return_counts=True)
        keep=np.isin(lab,ids[cnt>1200])  
        keep&=np.zeros_like(keep); 
        keep[y0:y1,x0:x1]=np.isin(lab[y0:y1,x0:x1],ids[cnt>1200])
        keep=nd.binary_opening(keep,iterations=1)
        alpha=np.clip((d-20)/50,0,1)*nd.binary_dilation(keep,iterations=1)
        alpha=np.where(nd.binary_erosion(keep,iterations=2),1.0,alpha)
        alpha=np.where(d<26,0.0,alpha)            # background colour showing between the legs stays clear
        # decontaminate: edge colour from interior
        core=nd.binary_erosion(keep,iterations=3)
        _,(iy,ix)=nd.distance_transform_edt(~core,return_indices=True)
        rgb=np.where((alpha>0.98)[...,None],a,a[iy,ix])
        rgba=np.dstack([rgb,alpha*255]).astype(np.uint8)
        bb=Image.fromarray(rgba[...,3]).point(lambda v:255 if v>60 else 0).getbbox()
        im2=Image.fromarray(rgba,"RGBA").crop(bb)
        im2=im2.resize((max(1,int(im2.width*scale)),max(1,int(im2.height*scale))),Image.LANCZOS)
        out.append(im2)
    return out
cols=[(0,336),(336,672),(672,1008),(1008,1344)]; rows=[(0,378),(378,756)]
cell=lambda r,c:(cols[c][0],rows[r][0],cols[c][1],rows[r][1])
a=mask_and_cut("sheet1_matched.png",[cell(i//4,i%4) for i in range(8)],2.45)
q=[(0,0,672,378),(672,0,1344,378),(0,378,672,756),(672,378,1344,756)]
b=mask_and_cut("sheet2_matched.png",q,1.57)
poses={"walk":a[0],"run":a[1],"jump":a[4],"slash":a[6],"roar":a[7],"crouch":b[0],"coil":b[1],"sting":b[2],"bite":b[3]}
import pickle; pickle.dump(poses,open("poses.pkl","wb"))
for k,v in poses.items(): print(k,v.size)
tw=sum(v.width for v in poses.values())+20*len(poses); th=max(v.height for v in poses.values())+20
c=Image.new("RGBA",(tw,th),(40,110,100,255)); x=10
for v in poses.values(): c.alpha_composite(v,(x,th-10-v.height)); x+=v.width+20
c.convert("RGB").save("poses_preview.png")

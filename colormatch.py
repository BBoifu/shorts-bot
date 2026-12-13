import numpy as np
from PIL import Image
from scipy import ndimage as nd
D="/mnt/user-data/attachments/80a413b5-d967-57f6-8a70-a5e3069303cb/"
ref=np.asarray(Image.open("/tmp/hy/dm/ref.png").convert("RGB")).astype(float)
def fg(a):
    bgc=np.median(np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3)]),0)
    m=np.abs(a-bgc).sum(2)>38
    m=nd.binary_opening(m,iterations=1); return m,bgc
def lab(a):
    from skimage import color
    return color.rgb2lab(a/255.)
def match(src_path,out):
    from skimage import color
    s=np.asarray(Image.open(src_path).convert("RGB")).astype(float)
    ms,bg=fg(s); mr,_=fg(ref)
    sl=lab(s); rl=lab(ref)
    out_l=sl.copy()
    for c in range(3):
        a=sl[...,c][ms]; b=rl[...,c][mr]
        # quantile (histogram) matching of the lion pixels only
        q=np.linspace(0,1,513); qa=np.quantile(a,q); qb=np.quantile(b,q)
        out_l[...,c]=np.where(ms,np.interp(sl[...,c],qa,qb),sl[...,c])
    rgb=np.clip(color.lab2rgb(out_l),0,1)*255
    res=np.where(ms[...,None],rgb,s)                      # background untouched
    Image.fromarray(res.astype(np.uint8)).save(out)
    print(out,"fg px",ms.sum(),"mean before",s[ms].mean(0).round(),"after",res[ms].mean(0).round(),"ref",ref[mr].mean(0).round())
match(D+"3dfbbb64-image.png","sheet1_matched.png")
match(D+"5e7810ad-image.png","sheet2_matched.png")

import sys, numpy as np, io, base64
sys.path.insert(0,"/tmp/claude-0/-home-claude/80a413b5-d967-57f6-8a70-a5e3069303cb/scratchpad/bot")
import rigwalk as r
from PIL import Image
import toon
src=toon._sprite_set("lion")["frames"][0].convert("RGBA")
a=np.asarray(src).copy()
H=a.shape[0]
lum=a[...,:3].astype(float).mean(2)
a[int(H*0.955):,:,3]=np.where(lum[int(H*0.955):]<125,0,a[int(H*0.955):,:,3])   # the baked ground smear
src=Image.fromarray(a,"RGBA")
rig=dict(legs={"HN":[(255,235),(215,300),(200,375),(185,432)],"HF":[(285,250),(270,315),(300,375),(330,432)],
                "FF":[(450,250),(450,315),(455,375),(475,435)],"FN":[(545,265),(545,325),(555,385),(580,435)]},
         width=[34,24,16,14], bsig=8.0, scale=1)
stride=float(sys.argv[1]) if len(sys.argv)>1 else 71; lift=float(sys.argv[2]) if len(sys.argv)>2 else 35
frames=[src]+[r.render_frame(src,rig,i/8,stride=stride,lift=lift) for i in range(8)]
bb=None
for f in frames:
    b=f.getchannel("A").point(lambda v:255 if v>40 else 0).getbbox(); bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
frames=[f.crop(bb) for f in frames]
print("size",frames[0].size,"bb",bb)
import pickle; pickle.dump((frames,bb,rig,stride,lift),open("lion_frames.pkl","wb"))
w,h=frames[0].size
sh=Image.new("RGBA",(w*4,h*2),(48,60,86,255))
for i,k in enumerate(range(1,9)): sh.alpha_composite(frames[k],((i%4)*w,(i//4)*h))
sh.convert("RGB").save("/tmp/hy/lion_walk_sheet.png")

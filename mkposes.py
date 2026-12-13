import pickle,io,base64,sys
name,doc=sys.argv[1],sys.argv[2]
p=pickle.load(open("poses.pkl","rb")); air={"run":0.20,"jump":0.30}
L=[f'"""Painted action poses of {doc} (facing right), cut from the owner\'s Gemini pose sheet and colour-matched to the reference. Pixels are in the {name} sprite space. roar = howl / roar."""','AIR = %r'%air,"POSES = {"]
for k in p:
    im=p[k]; b=io.BytesIO(); im.save(b,"WEBP",quality=92,method=6)
    L.append(f'"{k}": ({im.width}, {im.height}, "{base64.b64encode(b.getvalue()).decode()}"),')
L.append("}")
open(f"{name}posessprites.py","w").write("\n".join(L)+"\n")

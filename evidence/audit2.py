import sys,os,json
sys.path.insert(0,os.getcwd())
import toon
def info(sp): 
    nm=toon._spr_name(sp)
    return dict(kind=sp.get("kind"),hybrid=bool(sp.get("hybrid")),painted_key=sp.get("painted"),sprite=bool(toon._sprite_set(nm)),is_painted=bool(toon._is_painted(sp)))
out={}
print("SPECIES:",sorted(toon.SPECIES)[:60] if hasattr(toon,"SPECIES") else None)
for a in sorted(toon.ANIMALS):
    r={"animal_spec":info(toon.animal_spec(a))}
    try: r["pure_spec"]=info(toon.pure_spec(a))
    except Exception as e: r["pure_spec"]="ERR "+str(e)[:60]
    out[a]=r
for n in ["trex","spinosaurus","triceratops","stegosaurus","brachiosaurus","rhino","zebra","deer","porcupine","tiger","leopard","panther","hyena","alligator"]:
    r={"animal_spec":info(toon.animal_spec(n))}
    try: r["pure_spec"]=info(toon.pure_spec(n))
    except Exception as e: r["pure_spec"]="ERR "+str(e)[:60]
    out[n]=r
print("dino specs",{k:info(f()) for k,f in [("rex_spec",toon.rex_spec),("trike_spec",toon.trike_spec),("sauro_spec",toon.sauro_spec)]})
# folk
import zlib
for a in ["wolf","fox","bull","bear","lion","cheetah","crocodile","hyena","deer","snake","owl","bat"]:
    for body in ["beast","serpent","theropod","dragon"]:
        sp=toon.folk_creature(a,{"body":body})
        out.setdefault("folk_"+a,{})[body]=info(sp)
for k,v in out.items(): print(k, json.dumps(v)[:330])
json.dump(out,open("../audit2.json","w"),indent=1,default=str)

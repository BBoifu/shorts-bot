import os, sys, subprocess, tempfile, wave
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import make_short as m
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok = ok and bool(c)
td = tempfile.mkdtemp(); m.WORK = __import__("pathlib").Path(td)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "30", "-c:a", "pcm_s16le", td + "/mix.wav"], check=True)
scenes = [{"dur": 5.0} for _ in range(6)]
logged = [("sizecomp", 1), ("sound", 2), ("evidence", 3), ("nightcam", 4), ("replay", 5)]
n = m.explainer_sound("mix.wav", scenes, logged)
check("effects were mixed", n >= 10)
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768, w.getframerate(), w.getnchannels()
a, sr, ch = rd(td + "/mix.wav")
check("length is unchanged (30 s)", abs(len(a) / sr / ch - 30.0) < 0.1)
a = a.reshape(-1, ch).mean(1)
seg = lambda s0, s1: float(np.abs(a[int(s0 * sr):int(s1 * sr)]).max())
check("silence where no scene has an effect (0-5 s)", seg(0, 5) < 1e-4)
check("size comparison scene has a boom", seg(5, 9) > 0.1)
check("every effect stays below the limiter", float(np.abs(a).max()) <= 0.96)
check("an unknown or out-of-range scene is ignored", m.explainer_sound("mix.wav", scenes, [("stalker", 1), ("sizecomp", 99)]) == 0)

# ---- river sound
import subprocess as _sp
_sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "40", "-c:a", "pcm_s16le", td + "/mix.wav"], check=True)
durs = [6.0, 5.0, 5.0, 5.0, 5.0, 7.0, 7.0]
raw = {2: ("rivside", 0.0, 1.0), 3: ("rivgrab", 0.0, 1.0), 4: ("rivfight", 0.0, 1.0), 5: ("rivrip", 0.0, 1.0), 6: ("rivemerge", 0.0, 1.0)}
n2 = m.river_sound("mix.wav", durs, raw)
print("river effects", n2)
b, sr2, ch2 = rd(td + "/mix.wav")
b = b.reshape(-1, ch2).mean(1)
seg2 = lambda s0, s1: float(np.abs(b[int(s0 * sr2):int(s1 * sr2)]).max())
check("river effects were mixed", n2 >= 20)
check("the first scenes (no river beat) stay silent", seg2(0, 11) < 1e-4)
check("the tearing scene is loud", seg2(21, 26) > 0.1)
check("the rise has a rumble", seg2(26, 33) > 0.05)
check("length unchanged", abs(len(b) / sr2 - 40.0) < 0.1)
check("nothing clips", float(np.abs(b).max()) <= 0.96)
print("ALL EXPLAINER+RIVER SOUND CHECKS PASSED" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)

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
print("ALL EXPLAINER SOUND CHECKS PASSED" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)

import os, sys, wave
os.environ["OUT_RES"] = "1080"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import make_short as m
sr = 22050
sig = []
def tone(d): return (np.sin(2 * np.pi * 180 * np.arange(int(sr * d)) / sr) * 0.4)
def gap(d): return np.zeros(int(sr * d))
# "one two, three four": sounding 1.0s, a 0.6s pause after "two," then 1.0s
sig = np.concatenate([tone(1.0), gap(0.6), tone(1.0)])
p = m.WORK / "t_pace.wav"
m.WORK.mkdir(exist_ok=True)
with wave.open(str(p), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((sig * 32767).astype(np.int16).tobytes())
w = m.spoken_words(p, 0.0, 2.6, "one two, three four")
assert len(w) == 4
assert w[2][0] > 1.5, w          # the third word starts AFTER the pause, as in the audio (an even split would say about 1.3)
assert w[1][1] <= 1.75, w
assert all(w[i][0] <= w[i + 1][0] for i in range(3))
assert m.MAX_SPEEDUP <= 1.06
print("pace ok", [(round(a, 2), round(b, 2), t) for a, b, t in w])

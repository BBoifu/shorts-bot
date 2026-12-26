import sys, subprocess, pathlib
from PIL import Image, ImageDraw
star = sys.argv[1]; base = pathlib.Path("/mnt/user-data/outputs/nightreel_dev/stage2/episodes") / star / "output"
mp4 = base / "short.mp4"
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)]).decode())
N = 20; cols = 5
frames = []
for k in range(N):
    t = 0.2 + (dur - 0.6) * k / (N - 1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=216:-1", "/tmp/_f.png"], check=True)
    frames.append((t, Image.open("/tmp/_f.png").convert("RGB")))
w, h = frames[0][1].size; rows = (N + cols - 1) // cols
S = Image.new("RGB", (w * cols, (h + 12) * rows), "white"); d = ImageDraw.Draw(S)
for i, (t, f) in enumerate(frames):
    x, y = (i % cols) * w, (i // cols) * (h + 12); d.text((x + 2, y), f"{t:.1f}s", fill="black"); S.paste(f, (x, y + 12))
out = base.parent / f"{star}_episode_sheet.png"; S.save(out); print(out, S.size, round(dur, 1))

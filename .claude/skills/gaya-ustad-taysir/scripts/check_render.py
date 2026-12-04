"""Cek hasil render gaya-ustad-taysir: durasi, selisih SFX vs dialog (target >= 10 dB), dan lembar frame tiap 3 s.
Pakai (di folder proyek): python3 ../.claude/skills/gaya-ustad-taysir/scripts/check_render.py "../hasil/<nama>.mp4" [lembar.png]
"""
import re, subprocess, sys, tempfile, os
import numpy as np
from PIL import Image

render = sys.argv[1]
sheet = sys.argv[2] if len(sys.argv) > 2 else os.path.join(tempfile.gettempdir(), "en_render.png")
tmp = tempfile.mkdtemp()


def pcm(path, extra=()):
    out = os.path.join(tmp, os.path.basename(path) + ".raw")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, *extra, "-ac", "1", "-ar", "16000", "-f", "f32le", out], check=True)
    return np.fromfile(out, np.float32)


dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", render],
                           capture_output=True, text=True).stdout)
print(f"durasi render: {dur:.2f} s")
r, o = pcm(render), pcm("assets/source.mp4")
n = min(len(r), len(o)); r, o = r[:n], o[:n]; d = r - o
html = open("index.html").read()
starts = [float(x) for x in re.findall(r'<audio id="\w+" class="clip" src="[^"]+" data-start="([0-9.]+)"', html)]
worst, rows = 99, []
for s in starts:
    a = int(s * 16000); b = a + 9600
    if b > n:
        continue
    dl = 20 * np.log10(np.sqrt(np.mean(o[a:b] ** 2)) + 1e-9)
    sx = 20 * np.log10(np.sqrt(np.mean(d[a:b] ** 2)) + 1e-9)
    worst = min(worst, dl - sx)
    if dl - sx < 10:
        rows.append(f"  TERLALU KERAS @ {s:.2f}s: dialog {dl:.1f} dB, sfx {sx:.1f} dB, selisih {dl-sx:.1f}")
print("\n".join(rows) or "  semua SFX >= 10 dB di bawah dialog")
print(f"selisih terburuk: {worst:.1f} dB (target >= 10)")

ims = []
for t in np.arange(0.5, dur, 3.0):
    p = os.path.join(tmp, f"f{t:05.1f}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", render, "-frames:v", "1", "-vf", "scale=180:-1", p], check=True)
    ims.append(Image.open(p))
w, h = ims[0].size; cols = 7
out = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
for k, im in enumerate(ims):
    out.paste(im, ((k % cols) * w, (k // cols) * h))
out.save(sheet)
print("lembar frame tiap 3 s:", sheet)

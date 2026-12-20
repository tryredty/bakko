"""Monte les séquences capturées (.tmp-tts/seq/<nom>, temps réel ~60 i/s) en MP4 30 i/s pour l'écran du téléphone.

Le départ est la 1re image qui change (le clic « valider »). Sortie : assets/screens/<nom>.mp4 (780 × 1688)
et assets/screens/seq.json (durée de chaque séquence).
    python montage.py
"""
import json
import os
import subprocess

import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
SEQ = os.path.join(D, ".tmp-tts", "seq")
OUT = os.path.join(D, "assets", "screens")
FPS = 30
info = {}
for name in sorted(os.listdir(SEQ)):
    meta = json.load(open(os.path.join(SEQ, name, "frames.json")))
    fr = meta["frames"]
    a0 = np.asarray(Image.open(os.path.join(SEQ, name, fr[0]["file"])).convert("L"), np.float32)
    start = 0
    for k, f in enumerate(fr):
        a = np.asarray(Image.open(os.path.join(SEQ, name, f["file"])).convert("L"), np.float32)
        if np.mean(np.abs(a - a0)) > 2.0:
            start = max(0, k - 1)
            break
    t0 = fr[start]["t"]
    ts = [f["t"] - t0 for f in fr]
    dur = ts[-1] + 0.2
    lst = os.path.join(SEQ, name, "liste.txt")
    with open(lst, "w") as fh:
        n = int(dur * FPS)
        j = start
        for i in range(n):
            t = i / FPS
            while j + 1 < len(fr) and ts[j + 1] <= t + 1e-6:
                j += 1
            fh.write(f"file '{fr[j]['file']}'\nduration {1 / FPS:.6f}\n")
        fh.write(f"file '{fr[j]['file']}'\n")
    dst = os.path.join(OUT, name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
                    f"fps={FPS},scale=780:1688:flags=lanczos,unsharp=5:5:0.6", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-an", dst], check=True, cwd=os.path.join(SEQ, name))
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                             capture_output=True, text=True).stdout)
    info[name] = round(d, 3)
    print(f"{name} : départ image {start}, {d:.2f} s")
json.dump(info, open(os.path.join(OUT, "seq.json"), "w"), indent=1)

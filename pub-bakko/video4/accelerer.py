"""Accélère chaque réplique (atempo, hauteur conservée) et met à l'échelle les temps mot à mot d'audio_meta.json.
    python accelerer.py 1.07      (à lancer une seule fois après voix.py --take=N et realigner.py)
"""
import json
import os
import shutil
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
k = float(sys.argv[1])
meta_p = os.path.join(D, "audio_meta.json")
meta = json.load(open(meta_p, encoding="utf-8"))
assert not meta.get("tempo"), "déjà accéléré"
for v in meta["voices"]:
    p = os.path.join(D, v["path"])
    tmp = p + ".tmp.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-af", f"atempo={k}", tmp], check=True)
    shutil.move(tmp, p)
    for x in v["words"]:
        x["start"] = round(x["start"] / k, 3)
        x["end"] = round(x["end"] / k, 3)
meta["tempo"] = k
json.dump(meta, open(meta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("accéléré ×", k)

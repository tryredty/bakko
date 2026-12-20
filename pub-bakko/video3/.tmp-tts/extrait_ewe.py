import re, subprocess, sys, os
T = os.path.dirname(os.path.abspath(__file__))
def sil(p, d=0.2):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", f"silencedetect=n=-40dB:d={d}", "-f", "null", "-"], capture_output=True, text=True).stderr
    return list(zip(map(float, re.findall(r"silence_start: (-?[\d.]+)", o)), map(float, re.findall(r"silence_end: ([\d.]+)", o))))
def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
def cut(src, a, b, dst):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"atrim={a:.3f}:{b:.3f},asetpts=N/SR/TB", "-ar", "44100", "-ac", "1", dst], check=True)
for k in (1, 2):
    p = f"{T}/var_woe_{k}.wav"; s = [x for x in sil(p) if x[0] > 2.0]
    a, b = max(s[:3], key=lambda x: x[1] - x[0])  # la pause qui sépare Ama de Kossi
    cut(p, 0, a + 0.1, f"{T}/woe_{k}.wav"); print("woe", k, round(a, 2), "s")
    p = f"{T}/var_akpe_{k}.wav"; s = [x for x in sil(p) if x[1] < dur(p) - 0.05]
    a, b = s[-1]
    cut(p, b - 0.06, dur(p), f"{T}/akpe_{k}.wav"); print("akpe", k, round(dur(p) - b, 2), "s")

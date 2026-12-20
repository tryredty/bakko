"""Trombone triste « wah wah wah waaah » synthétisé (pas d'échantillon externe) -> assets/audio/sad.wav"""
import os
import subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sr = 48000
notes = [(311.13, 0.28), (293.66, 0.28), (277.18, 0.28), (261.63, 1.15)]  # mi b, ré, ré b, do : descente chromatique
out = []
for i, (f0, dur) in enumerate(notes):
    n = int(dur * sr)
    t = np.arange(n) / sr
    last = i == len(notes) - 1
    vib = 1 + (0.018 * np.clip((t - 0.25) / 0.4, 0, 1) * np.sin(2 * np.pi * 5.5 * t) if last else 0)
    droop = 1 - (0.035 * np.clip((t - 0.7) / 0.45, 0, 1) if last else 0)
    phase = 2 * np.pi * np.cumsum(f0 * vib * droop) / sr
    b = 0.95 - 0.6 * np.sin(np.pi * np.clip(t / dur, 0, 1))  # « wah » : sombre -> brillant -> sombre
    x = sum((1 / k) * np.exp(-k * b * 0.55) * np.sin(k * phase) for k in range(1, 12))
    env = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.07)
    if last:
        env *= np.exp(-np.clip(t - 0.6, 0, None) * 1.6)
    out.append(x * env)
    out.append(np.zeros(int(0.03 * sr)))
y = np.concatenate(out)
y = y / np.abs(y).max() * 0.5
dst = os.path.join(D, "assets", "audio", "sad.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                "-af", "lowpass=f=3200,highpass=f=90", dst], input=y.astype(np.float32).tobytes(), check=True)
print(dst, round(len(y) / sr, 2), "s")

#!/usr/bin/env python3
"""Limpa a fala do V1: redução de ruído não estacionária (noisereduce) + RNNoise (rede neural de voz, roda local)
+ portão pela probabilidade de fala do RNNoise (fora da fala vira silêncio). Saída: work/v1_voz_limpa.wav + work/v1_vad.npy"""
import os, subprocess, numpy as np, noisereduce as nr
from scipy.io import wavfile
from pyrnnoise import RNNoise
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", P("source/V1_IMG_2707.mov"), "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90,lowpass=f=9000",
                      "-f", "s16le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
y = nr.reduce_noise(y=x, sr=SR, stationary=False, prop_decrease=0.85, n_fft=2048, time_mask_smooth_ms=60, freq_mask_smooth_hz=300)
den = RNNoise(SR); probs = []; outs = []
for p, fr in den.denoise_chunk((np.clip(y, -1, 1) * 32767).astype(np.int16), partial=True):
    probs.append(float(np.mean(p))); outs.append(np.asarray(fr).reshape(-1))
z = np.concatenate(outs).astype(np.float32); z = z / 32768 if np.abs(z).max() > 2 else z
z = z[:len(x)]; probs = np.array(probs); hop = len(z) / len(probs)
# portão: probabilidade de fala suavizada, ataque rápido, soltura lenta
g = np.zeros_like(probs); s = 0
for i, p in enumerate(probs):
    tgt = 1.0 if p > 0.45 else 0.0
    s = s + (tgt - s) * (0.5 if tgt > s else 0.06); g[i] = s
gs = np.interp(np.arange(len(z)), (np.arange(len(g)) + 0.5) * hop, g)
z = z * (0.06 + 0.94 * gs)
np.save(P("work/v1_vad.npy"), np.stack([(np.arange(len(probs)) + 0.5) * hop / SR, probs]))
wavfile.write(P("work/v1_voz_limpa.wav"), SR, (np.clip(z / (np.abs(z).max() + 1e-9) * 0.9, -1, 1) * 32767).astype(np.int16))
def db(v): return 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-9)
for nm, v in (("orig", x), ("limpo", z / (np.abs(z).max() + 1e-9) * np.abs(x).max())):
    seg = [db(v[int(t * SR):int((t + 0.1) * SR)]) for t in np.arange(0, len(v) / SR - 0.1, 0.1)]
    print(nm, " ".join(f"{s_:.0f}" for s_ in seg))
print("fala:", " ".join(f"{t:.2f}:{p:.2f}" for t, p in zip(((np.arange(len(probs)) + 0.5) * hop / SR)[::5], probs[::5])))

#!/usr/bin/env python3
"""Versão "200% mais cinematográfica" do vídeo pronto do cliente (20,4 s, 60 fps, música 120 BPM, cortes na batida).
Sem IA e sem mexer no tempo da música: rampa de velocidade DENTRO de cada cena (rápido logo após o corte, câmera lenta
no fim, mesma duração), transição com chicote + zoom + flash + aberração cromática no corte, pulso de zoom nas batidas,
cor de cinema (pretos densos, sombra fria leve, alta quente, halação, vinheta, grão) e whoosh nos cortes.
    python3 render.py
"""
import os, subprocess
import numpy as np, cv2
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 60, 48000
SRC = P("source/src.mov"); OUT = P("../../entrega/guerreirosgrill_cinematografico_200.mp4")
CUTS = [0, 87, 177, 295, 327, 415, 507, 595, 687, 807, 927]          # quadros (60 fps) dos cortes detectados
NTOT = 1225; LOGO = int(17.85 * FPS)                                   # logo entra ~17,85 s
BEATS = [round((0.45 + 0.5 * k) * FPS) for k in range(40)]             # batida a cada 0,5 s (x,45 / x,95)

def ramp(u):                                                           # rápido → câmera lenta, mesma duração
    return 0.5 * u + 0.5 * (1 - (1 - u) ** 2)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R = np.hypot((xx - W / 2) / (W * 0.55), (yy - H / 2) / (H * 0.55))
VIG = (1 - 0.30 * np.clip(R - 0.45, 0, 1) / 0.55)[..., None]
rng = np.random.default_rng(3); GRN = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.7) for _ in range(6)]
for g in GRN: g /= g.std()
x_ = np.arange(256, dtype=np.float32) / 255
SS = x_ * x_ * (3 - 2 * x_)                                            # curva S suave
SC = np.clip(0.5 + ((0.7 * x_ + 0.3 * SS) - 0.5) * 1.10, 0, 1) * 255   # leve S + contraste
def grade(f, j, k=1.0):
    g = SC[np.clip(f, 0, 255).astype(np.uint8)]
    L = (g @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
    D = np.clip((0.28 - L) / 0.28, 0, 1)                                                               # só o preto profundo esfria
    g = g + np.concatenate([-3 * D + 9 * L, 2 * L, 4 * D - 6 * L], axis=2)                            # carne e altas quentes
    g = g * (0.985 + 0.015 * L) + 3                                                                    # sem afundar os médios
    small = cv2.resize(np.clip(g - 185, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = g + cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H)) * np.array([0.65, 0.35, 0.15], np.float32)  # halação
    g = g * VIG + (GRN[j % 6] * 2.8)[..., None]
    return f * (1 - k) + g * k if k < 1 else g
KH = {}
def dblur(f, k, d):
    k = int(k) | 1
    if k < 3: return f
    if (k, d) not in KH:
        K = np.zeros((k, k), np.float32); c = k // 2
        for t in np.linspace(-c, c, 2 * k): K[int(round(c + d[1] * t)), int(round(c + d[0] * t))] = 1
        KH[(k, d)] = K / K.sum()
    return cv2.filter2D(f, -1, KH[(k, d)], borderType=cv2.BORDER_REFLECT)
def zoom(f, z, ox=0.0, oy=0.0):
    if abs(z - 1) < 1e-3 and not ox and not oy: return f
    M = np.float32([[z, 0, W / 2 * (1 - z) + ox], [0, z, H / 2 * (1 - z) + oy]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def chroma(f, s):
    s = int(round(s))
    if s < 1: return f
    o = f.copy(); o[:, s:, 0] = f[:, :-s, 0]; o[:, :-s, 2] = f[:, s:, 2]; return o

DIRS = [(1, 0), (-1, 0), (0, 1), (1, 0), (-1, 0), (0, -1), (1, 0), (-1, 0), (1, 0), (0, 1)]
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
def rd():
    b = dec.stdout.read(W * H * 3)
    return None if len(b) < W * H * 3 else np.frombuffer(b, np.uint8).reshape(H, W, 3)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", P("work/video.mp4")], stdin=subprocess.PIPE)
SEGS = [(CUTS[i], CUTS[i + 1] if i + 1 < len(CUTS) else NTOT) for i in range(len(CUTS))]
g = 0
for si, (a, b) in enumerate(SEGS):
    n = b - a; last_seg = si == len(SEGS) - 1
    if not last_seg:
        buf = [rd() for _ in range(n)]; buf = [x for x in buf if x is not None]; n = len(buf)
    for j in range(n):
        if last_seg:
            fr = rd()
            if fr is None: break
            im = fr.astype(np.float32)
        else:
            src = ramp(j / max(1, n - 1)) * (n - 1); i0 = int(src); t_ = src - i0; i1 = min(n - 1, i0 + 1)
            im = buf[i0].astype(np.float32) * (1 - t_) + buf[i1].astype(np.float32) * t_ if t_ > 0.15 and t_ < 0.85 else buf[int(round(src))].astype(np.float32)
        z = 1.0; bl = 0; bd = (1, 0); ox = oy = 0.0; ca = 0; flash = 0
        # pulso nas batidas (fora dos cortes)
        for bt in BEATS:
            dt = g - bt
            if 0 <= dt < 14 and all(abs(bt - c) > 6 for c in CUTS) and g < LOGO: z += 0.025 * (1 - dt / 14) ** 2
        # saída do plano: empurra e borra no sentido do chicote
        if not last_seg and j >= n - 5:
            e = ((j - (n - 6)) / 5) ** 2; d = DIRS[si % len(DIRS)]; z += 0.06 * e; ox += d[0] * 160 * e; oy += d[1] * 160 * e; bl = 150 * e; bd = d
        # entrada do plano: chega do mesmo sentido, zoom que assenta, flash e aberração cromática
        if si > 0 and j < 9:
            e = (1 - j / 9) ** 2; d = DIRS[(si - 1) % len(DIRS)]; z += 0.09 * e; ox -= d[0] * 160 * e; oy -= d[1] * 160 * e
            if 150 * e > bl: bl = 150 * e; bd = d
            ca = 9 * e; flash = 0.28 * e if si in (1, 3, 5, 7, 9) else 0.12 * e
        im = zoom(im, z, ox, oy); im = dblur(im, bl, bd); im = chroma(im, ca)
        k = 1.0 if g < LOGO else max(0.45, 1 - (g - LOGO) / 30)      # no logo o look alivia pra não sujar a marca
        im = grade(im, g, k)
        if flash: im = im + flash * (255 - im) * np.array([1.0, 0.92, 0.78], np.float32)
        enc.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes()); g += 1
    if not last_seg: del buf
enc.stdin.close(); enc.wait(); dec.kill(); T = g / FPS

# áudio: música original + whoosh com o pico em cada corte + whoosh grave na entrada do logo
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
mus = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768; N = int(T * SR); mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))[:N]
def sfx(name, gain):
    sr_, s = wavfile.read(P(f"../evento/assets/sfx/{name}.wav")); s = s.astype(np.float32) / (32768 if s.dtype == np.int16 else 1)
    if s.ndim == 1: s = np.stack([s, s], 1)
    if sr_ != SR: s = cv2.resize(s, (2, int(len(s) * SR / sr_)), interpolation=cv2.INTER_LINEAR)
    s = s / (np.abs(s).max() + 1e-9) * gain; return s, int(np.argmax(np.abs(s).sum(1)))
mix = mus.copy(); wf, pf = sfx("whooshfast", 0.20)
for c in CUTS[1:]:
    i0 = int(c / FPS * SR) - pf
    if i0 > 0: m = min(len(wf), N - i0); mix[i0:i0 + m] += wf[:m]
wl, pl = sfx("whooshlow", 0.25); i0 = int(LOGO / FPS * SR) - pl
if i0 > 0: m = min(len(wl), N - i0); mix[i0:i0 + m] += wl[:m]
wavfile.write(P("work/audio.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video.mp4"), "-i", P("work/audio.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "16M", "-maxrate", "20M", "-bufsize", "30M", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT], check=True)
print(OUT, f"{T:.2f} s")

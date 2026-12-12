#!/usr/bin/env python3
"""Evento no Guerreiros Grill — rascunho 1 (faltam vídeos de comida que o cliente vai mandar).
V1 gancho (fala do Fabrício, ruído de fundo reduzido) → V2 carvão ⇢ V3 churrasqueira → V4 espeto ⇢ V5 grelha.
Cor natural do iPhone. Trocas escondidas num chicote de câmera no sentido do movimento de cada plano.
    python3 render.py
"""
import os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
OUT = P("../../entrega/guerreirosgrill_evento_v1.mp4")
FONT = P("assets/Poppins-Black.ttf")
# (arquivo, início, fim, zoom, chicote de saída (dx, dy) = sentido em que a imagem corre)
SHOTS = [("V1_IMG_2707", 0.00, 2.99, 1.00, (-1, 0)),
         ("V2_IMG_2690", 0.25, 2.60, 1.05, (1, 1)),      # carvão → churrasqueira entra correndo pra direita/baixo (igual ao V3)
         ("V3_IMG_2711", 0.00, 3.85, 1.00, (0, -1)),     # termina subindo
         ("V4_IMG_2695", 0.00, 3.62, 1.00, (-1, 0)),     # espeto → grelha entra correndo pra esquerda (igual ao V5)
         ("V5_IMG_2710", 0.00, 3.55, 1.00, None)]
WH, DIST = 6, 380

def frames(f, a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", P(f"source/{f}.mov"),
                          "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
KH = {}
def dblur(f, k, d):
    k = int(k) | 1
    if k < 3: return f
    key = (k, d)
    if key not in KH:
        K = np.zeros((k, k), np.float32); c = k // 2; n = np.hypot(*d); ux, uy = d[0] / n, d[1] / n
        for t in np.linspace(-c, c, k * 2): K[int(round(c + uy * t)), int(round(c + ux * t))] = 1
        KH[key] = K / K.sum()
    return cv2.filter2D(f, -1, KH[key], borderType=cv2.BORDER_REFLECT)

# legenda-gancho: EVENTO É NO / GUERREIROS GRILL (amarelo), contorno preto, entra com pop
def word_img(txt, sz, col):
    f = ImageFont.truetype(FONT, sz); tw = int(f.getlength(txt)); a, d = f.getmetrics(); pad = 30
    im = Image.new("RGBA", (tw + 2 * pad, a + d + 2 * pad), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.text((pad, pad), txt, font=f, fill=col + (255,), stroke_width=max(6, sz // 14), stroke_fill=(0, 0, 0, 255))
    A = np.array(im, np.float32) / 255; return A
L1 = word_img("EVENTO É NO", 128, (255, 255, 255)); L2 = word_img("GUERREIROS GRILL", 150, (245, 196, 0))
while L2.shape[1] > W - 60: L2 = word_img("GUERREIROS GRILL", int(150 * (W - 80) / L2.shape[1]), (245, 196, 0))
def paste(f, A, cx, cy, s, al):
    if al <= 0: return
    if abs(s - 1) > 1e-3: A = cv2.resize(A, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    h, w = A.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h); sub = A[ya - y0:yb - y0, xa - x0:xb - x0]
    sh = cv2.GaussianBlur(sub[..., 3], (0, 0), 10) * 0.5 * al; reg = f[ya:yb, xa:xb]; reg *= (1 - sh)[..., None]
    a = sub[..., 3:4] * al; reg[:] = reg * (1 - a) + sub[..., :3] * 255 * a
def pop(t, t0):
    k = (t - t0) / 0.18
    if k < 0: return 0, 0
    return (1.25 - 0.25 * min(1, k) ** 0.5 if k < 1 else 1.0), min(1, k * 2)
def hook(f, t):
    s, a = pop(t, 0.0) if t > 0 else (1.0, 1.0); paste(f, L1, W / 2, 1050, s, a)
    s, a = pop(t, 0.55); paste(f, L2, W / 2, 1050 + 150, s, a)

os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", P("work/video.mp4")], stdin=subprocess.PIPE)
g = 0; last = None; prev = None; T0 = []
for si, (f_, a, b, z, d) in enumerate(SHOTS):
    fr = frames(f_, a, b); n = len(fr); T0.append(g / FPS)
    for j in range(n):
        im = fr[j].astype(np.float32); ox = oy = 0.0; bl = 0; bd = (1, 0)
        if d and j >= n - WH:
            e = ((j - (n - WH) + 1) / WH) ** 2; ox += d[0] * DIST * e; oy += d[1] * DIST * e; bl = 240 * e; bd = d
        if prev and j < WH:
            e = (1 - j / WH) ** 2; ox -= prev[0] * DIST * e; oy -= prev[1] * DIST * e
            if 240 * e > bl: bl = 240 * e; bd = prev
        if z != 1 or ox or oy:
            M = np.float32([[z, 0, W / 2 * (1 - z) + ox], [0, z, H / 2 * (1 - z) + oy]])
            im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        im = dblur(im, bl, bd)
        if prev and j < 2 and last is not None: w_ = (0.5, 0.2)[j]; im = im * (1 - w_) + last * w_
        if d and j == n - 1: last = im.copy()
        if si == 0: hook(im, j / FPS)
        enc.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes()); g += 1
    prev = d
enc.stdin.close(); enc.wait(); T = g / FPS

# áudio: fala do V1 limpa (passa-faixa + redução de ruído + compressor); depois o chiado real das churrasqueiras, mais baixo
def pcm(f, a, b, af):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-t", f"{b - max(0, a):.3f}", "-i", P(f"source/{f}.mov"), "-vn", "-af", af,
                          "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
N = int(T * SR); mix = np.zeros((N, 2), np.float32); rms = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
VOICE = "highpass=f=110,lowpass=f=7000,afftdn=nr=24:nf=-28:tn=1,agate=threshold=0.02:ratio=3:attack=5:release=180,acompressor=threshold=-20dB:ratio=3:makeup=4"
for si, ((f_, a, b, *_), t0) in enumerate(zip(SHOTS, T0)):
    pad = 0.12 if si else 0.0
    x_ = pcm(f_, a - pad, b + pad, VOICE if si == 0 else "highpass=f=80")
    x_ *= (0.16 if si == 0 else 0.045) / rms(x_)
    fd = int(0.2 * SR); 
    if si: x_[:fd] *= np.linspace(0, 1, fd)[:, None]
    x_[-fd:] *= np.linspace(1, 0, fd)[:, None]
    i0 = int((t0 - (pad if a - pad >= 0 else 0)) * SR); m = min(len(x_), N - i0); mix[i0:i0 + m] += x_[:m]
fo = int(0.4 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(P("work/audio.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video.mp4"), "-i", P("work/audio.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
print(OUT, f"{T:.2f} s")

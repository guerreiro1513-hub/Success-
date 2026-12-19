#!/usr/bin/env python3
"""Copia o texto do CapCut ("Já sabe onde garantir seu / Almoço", serifa amarela clara, entrando letra por letra)
e deixa ele no vídeo inteiro, por cima da versão cinematográfica.   python3 texto.py"""
import os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS = 1080, 1920, 60
SRC = P("../../entrega/guerreirosgrill_cinematografico_200.mp4"); OUT = P("../../entrega/guerreirosgrill_cinematografico_200_texto.mp4")
F = ImageFont.truetype(P("assets/Fraunces-36-800.ttf"), 76); COL = (250, 240, 170)
LINES = ["Já sabe onde garantir seu", "Almoço"]; Y = [180, 268]; TILT = 0.0; CHAR = 0.065
def render(nchars):
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = 0
    for line, y in zip(LINES, Y):
        x = (W - F.getlength(line)) / 2
        for c in line:
            if k >= nchars: break
            d.text((x, y - 120), c, font=F, fill=COL + (255,)); x += F.getlength(c); k += 1
        k += 0
    A = np.array(im.rotate(TILT, resample=Image.BICUBIC, center=(W / 2, 210)), np.float32) / 255
    sh = np.roll(cv2.GaussianBlur(A[..., 3], (0, 0), 6), (5, 3), (0, 1)) * 0.85
    return A, sh
TOTAL = sum(len(l) for l in LINES); CACHE = {}
GRAD = (0.36 * np.clip((560 - np.arange(560)) / 420, 0, 1) ** 1.6)[:, None].astype(np.float32)   # leve escurecido no topo pra ler
LOGO = 17.85                                                  # quando o logo aparece
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "16M", "-maxrate", "20M",
                        "-bufsize", "30M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
i = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    n = min(TOTAL, int(i / FPS / CHAR) + 1)
    if n not in CACHE: CACHE[n] = render(n)
    A, sh = CACHE[n]; reg = f[120:540]
    k = float(np.clip((LOGO - i / FPS) / 0.25, 0, 1))           # some em 0,25 s até o logo entrar
    if k > 0:
        f[:560] *= (1 - GRAD * k)[..., None]; reg *= (1 - sh * k)[..., None]; a = A[..., 3:4] * k; reg[:] = reg * (1 - a) + A[..., :3] * 255 * a
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); i += 1
enc.stdin.close(); enc.wait(); print(OUT, i)

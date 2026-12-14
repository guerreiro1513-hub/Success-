#!/usr/bin/env python3
"""Capa do carrossel "Confraternização" — IMG_2661. Foco só no Fabrício (verde, chapéu): ele nítido e iluminado,
o resto do salão desfocado e escuro (só pra mostrar que tem gente). Título no teto escurecido.
Só luz, cor e desfoque no vídeo real.   FMT=45|916 python3 confra_2661.py"""
import os, subprocess
import numpy as np, cv2, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS = 1080, 1920, 30
FMT = os.environ.get("FMT", "45"); OH, OY = (1350, 230) if FMT == "45" else (1920, 0)
SRC = P("source/IMG_2661.mov"); OUT = P(f"../../entrega/guerreirosgrill_confraternizacao_capa_{'4x5' if FMT == '45' else '9x16'}")
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
# posição do rosto do Fabrício (quadro, x, y) e da mulher da frente (quadro, x, y) — lidas quadro a quadro
FAB = [(0, .53, .38), (60, .57, .38), (75, .58, .38), (90, .62, .39), (105, .61, .40), (120, .57, .40), (131, .57, .40)]
MUL = [(0, .62, .58), (15, .73, .58), (30, .75, .58), (60, .79, .59), (90, .84, .60), (105, .85, .60), (131, .86, .60)]
ip = lambda K, i, c: float(np.interp(i, [k[0] for k in K], [k[c] for k in K]))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xn, yn = xx / W, yy / H

def fab_mask(i, sm):
    fx, fy = ip(FAB, i, 1), ip(FAB, i, 2); mx, my = ip(MUL, i, 1), ip(MUL, i, 2)
    head = (((xn - fx) / .075) ** 2 + ((yn - (fy - .028)) / .072) ** 2) < 1                                # cabeça + chapéu (justo)
    body = (xn > fx - .09) & (xn < fx + .14) & (yn > fy + .03) & (yn < .67)
    reg = cv2.GaussianBlur((head | body).astype(np.float32), (0, 0), 22)                                   # borda da região bem suave
    woman = cv2.GaussianBlur(((((xn - mx) / .13) ** 2 + ((yn - (my - .03)) / .11) ** 2) < 1).astype(np.float32)
                             + (yn > .65).astype(np.float32), (0, 0), 14)
    hat = cv2.dilate((sm > 0.15).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(np.float32)          # chapéu às vezes escapa da máscara
    hd = cv2.GaussianBlur(head.astype(np.float32), (0, 0), 6)
    nw = 1 - np.clip(woman, 0, 1)
    sharp = cv2.GaussianBlur((np.maximum(sm * reg, hd) * nw).astype(np.float32), (0, 0), 5)
    near = cv2.GaussianBlur(cv2.dilate((sm > 0.1).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(np.float32), (0, 0), 8)
    light = cv2.GaussianBlur((np.maximum(sm * reg, hd * near) * nw).astype(np.float32), (0, 0), 5)   # parede em volta da cabeça não acende
    return np.stack([sharp, light], 0)

x = np.arange(256, dtype=np.float32) / 255
CURVE = np.clip(x ** 1.15, 0, 1) * 255
def grade(f, m, i):
    f = CURVE[f].astype(np.float32)
    bg = cv2.GaussianBlur(f, (0, 0), 11)
    L = (bg @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    bg = (L + (bg - L) * 0.6)                                                              # salão: desfocado, menos cor
    fg = np.clip((f - 128) * 1.08 + 136, 0, 255)
    Ln = (fg @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
    fg = fg + np.concatenate([6 * Ln, 2 * Ln, -5 * Ln], axis=2)                            # luz quente nele
    m3 = m[0][..., None]; l3 = m[1][..., None]
    f = (fg * m3 + bg * (1 - m3)) * (0.40 + 0.60 * l3)                                    # o que não é ele fica escuro
    fx, fy = ip(FAB, i, 1), ip(FAB, i, 2)
    spot = 1 - 0.35 * np.clip(np.hypot((xn - fx) / .55, (yn - fy - .08) / .55) - 0.25, 0, 1)   # vinheta puxando o olho pra ele
    top = 0.35 + 0.65 * np.clip((yy - OY - 40) / 420, 0, 1)                                 # teto bem escuro pro título
    return f * (spot * top)[..., None]

FONT = P("../rolete/assets/PlayfairDisplay-Bold.ttf")
def layer(txt, sz, track, maxw):
    while True:
        f = ImageFont.truetype(FONT, sz); ws = [f.getlength(c) for c in txt]; tw = sum(ws) + track * (len(txt) - 1)
        if tw <= maxw: break
        sz -= 2
    a, d = f.getmetrics(); im = Image.new("L", (int(tw) + 40, a + d + 40), 0); dr = ImageDraw.Draw(im); x_ = 20
    for c, w_ in zip(txt, ws): dr.text((x_, 20), c, font=f, fill=255); x_ += w_ + track
    return np.array(im, np.float32) / 255
T1 = layer("CONFRATERNIZAÇÃO", 120, 2, 960); T2 = layer("GUERREIROS GRILL", 54, 16, 700)
YT = (70, 70 + T1.shape[0] - 18) if FMT == "45" else (250, 250 + T1.shape[0] - 18)
def title(f, t):
    for A, col, y0, t0 in ((T1, (255, 255, 255), YT[0], 0.10), (T2, (245, 196, 0), YT[1], 0.35)):
        k = np.clip((t - t0) / 0.5, 0, 1); k = 1 - (1 - k) ** 3
        if k <= 0: continue
        h, w = A.shape; x0 = (W - w) // 2; y = int(y0 + 30 * (1 - k))
        S = cv2.GaussianBlur(A, (0, 0), 12) * 0.75 * k; reg = f[y + 6:y + 6 + h, x0:x0 + w]; reg *= (1 - S[:reg.shape[0]])[..., None]
        a = (A * k)[..., None]; reg = f[y:y + h, x0:x0 + w]; reg[:] = reg * (1 - a) + np.array(col, np.float32) * a
    return f

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{OH}", "-r", str(FPS), "-i", "-", "-i", SRC,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT + ".mp4"], stdin=subprocess.PIPE)
prev = None; i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    sm = cv2.resize(seg.process(cv2.resize(f, (256, 455))).segmentation_mask, (W, H))
    sm = np.clip((sm - 0.12) / 0.3, 0, 1).astype(np.float32)
    m = fab_mask(i, sm); prev = m if prev is None else 0.6 * m + 0.4 * prev
    out = grade(f, prev, i)[OY:OY + OH]
    out = np.clip(title(out.copy(), i / FPS), 0, 255).astype(np.uint8)
    enc.stdin.write(out.tobytes())
    if i == 78: cv2.imwrite(OUT + ".jpg", cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])   # capa em foto
    i += 1
enc.stdin.close(); enc.wait(); print(OUT, i)

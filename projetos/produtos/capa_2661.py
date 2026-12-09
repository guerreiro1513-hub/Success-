#!/usr/bin/env python3
"""IMG_2661 — luz de capa: fundo e teto bem mais escuros (espaço pro texto), pessoas com luz quente e contraste,
vinheta. Só cor/luz, nada gerado.   python3 capa_2661.py [PREV]"""
import os, sys, subprocess
import numpy as np, cv2, mediapipe as mp
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS = 1080, 1920, 30
SRC = P("source/IMG_2661.mov"); OUT = P("../../entrega/guerreirosgrill_IMG_2661_capa.mp4")
PREV = len(sys.argv) > 1
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.45 * np.clip(np.hypot((xx - W * 0.5) / (W * 0.62), (yy - H * 0.55) / (H * 0.6)) - 0.35, 0, 1) / 0.65)[..., None]
TOP = (0.42 + 0.58 * np.clip((yy - H * 0.05) / (H * 0.33), 0, 1))[..., None]      # teto escuro: área do texto
BOT = (1 - 0.25 * np.clip((yy - H * 0.86) / (H * 0.14), 0, 1))[..., None]
x = np.arange(256, dtype=np.float32) / 255
CURVE = (np.clip(x ** 1.25, 0, 1) * 255)                                            # abaixa médios, segura altas
def grade(f, m):
    f = CURVE[f].astype(np.float32)
    L = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    bg = L + (f - L) * 0.75                                                         # fundo menos saturado
    fg = (f - 128) * 1.08 + 132                                                     # pessoas com contraste e um pouco mais de luz
    m3 = m[..., None]
    f = fg * m3 + bg * 0.55 * (1 - m3)
    Ln = np.clip(L / 255, 0, 1)
    f = f + np.concatenate([7 * Ln - 3 * (1 - Ln), 2 * Ln, -6 * Ln + 5 * (1 - Ln)], axis=2)   # altas quentes, sombras levemente frias
    f = f * VIG * TOP * BOT
    return np.clip(f, 0, 255)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
if not PREV:
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
mprev = None; i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    m = seg.process(cv2.resize(f, (256, 455))).segmentation_mask
    m = cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 9)
    m = np.clip((m - 0.25) / 0.5, 0, 1).astype(np.float32)
    mprev = m if mprev is None else 0.6 * m + 0.4 * mprev                          # máscara estável entre quadros
    out = grade(f, mprev).astype(np.uint8)
    if PREV:
        if i in (0, 60, 120):
            cv2.imwrite(P(f"work_prev_{i}.jpg"), cv2.cvtColor(np.hstack([f, out]), cv2.COLOR_RGB2BGR))
    else:
        enc.stdin.write(out.tobytes())
    i += 1
if not PREV: enc.stdin.close(); enc.wait()
print(OUT if not PREV else "prev", i)

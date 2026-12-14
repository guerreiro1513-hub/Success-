#!/usr/bin/env python3
"""Capa Confraternização — simples: vídeo inteiro escurecido por igual (sem recorte, sem desfoque),
título no meio da tela, visível desde o 1º quadro.   FMT=45|916 python3 confra_simples.py"""
import os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS = 1080, 1920, 30
FMT = os.environ.get("FMT", "45"); OH, OY = (1350, 230) if FMT == "45" else (1920, 0)
SRC = P("source/IMG_2661.mov"); OUT = P(f"../../entrega/guerreirosgrill_confraternizacao_{'4x5' if FMT == '45' else '9x16'}")
FONT = P("../rolete/assets/PlayfairDisplay-Bold.ttf")

yy, xx = np.mgrid[0:OH, 0:W].astype(np.float32)
VIG = 1 - 0.30 * np.clip(np.hypot((xx - W / 2) / (W * 0.6), (yy - OH / 2) / (OH * 0.6)) - 0.45, 0, 1) / 0.55
BAND = 1 - 0.30 * np.exp(-((yy - OH / 2) / (OH * 0.16)) ** 2)                 # faixa um pouco mais escura atrás do título
DARK = (0.50 * VIG * BAND)[..., None]
x = np.arange(256, dtype=np.float32) / 255; CURVE = np.clip(x ** 1.1, 0, 1) * 255

def text_img():
    im = Image.new("RGBA", (W, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def fit(txt, sz, track, maxw):
        while True:
            f = ImageFont.truetype(FONT, sz); tw = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
            if tw <= maxw: return f, tw
            sz -= 2
    def draw(txt, f, tw, track, y, col):
        x_ = (W - tw) / 2
        for c in txt: d.text((x_, y), c, font=f, fill=col); x_ += f.getlength(c) + track
    f1, w1 = fit("CONFRATERNIZAÇÃO", 130, 3, 940); f2, w2 = fit("GUERREIROS GRILL", 46, 18, 640)
    a1, d1 = f1.getmetrics(); a2, _ = f2.getmetrics()
    total = a1 + 30 + 4 + 30 + a2; y1 = OH / 2 - total / 2 - 10
    draw("CONFRATERNIZAÇÃO", f1, w1, 3, y1, (255, 255, 255, 255))
    yl = y1 + a1 + 30; d.rectangle([W / 2 - 70, yl, W / 2 + 70, yl + 3], fill=(245, 196, 0, 255))
    draw("GUERREIROS GRILL", f2, w2, 18, yl + 30, (245, 196, 0, 255))
    A = np.array(im, np.float32) / 255
    sh = cv2.GaussianBlur(A[..., 3], (0, 0), 16) * 0.8                               # sombra macia pra descolar do fundo
    return A, np.roll(sh, 6, axis=0)
TXT, SHD = text_img(); TA = TXT[..., 3:4]; TC = TXT[..., :3] * 255

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{OH}", "-r", str(FPS), "-i", "-", "-i", SRC,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT + ".mp4"], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = CURVE[np.frombuffer(buf, np.uint8).reshape(H, W, 3)[OY:OY + OH]] * DARK
    f = f * (1 - SHD[..., None]); f = f * (1 - TA) + TC * TA
    out = np.clip(f, 0, 255).astype(np.uint8); enc.stdin.write(out.tobytes())
    if i == 78: cv2.imwrite(OUT + ".jpg", cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    i += 1
enc.stdin.close(); enc.wait(); print(OUT, i)

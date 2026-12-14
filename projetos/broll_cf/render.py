#!/usr/bin/env python3
"""B-roll: costela, frango e um pouco de guarnição, cortes na batida da música gaúcha (90,5 BPM). 1080x1920, 30 fps.
    python3 render.py
"""
import os, subprocess, math
import numpy as np, cv2
from PIL import Image
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
U = "/root/.claude/uploads/b40f8901-e5bb-5f5b-bb95-5ed3a8f04463/"
SRC = dict(E4K=P("../historia/source/HOJE_E.mov"), FER=P("../ifood_insta/source/FER.mov"), TROP=P("../historia/source/HOJE_B.mov"),
           GRADE=P("../historia/source/HOJE_K.mov"), ROL=P("../ifood_insta/source/ROL.mov"), TENDA=U + "5954a3a1-copy_CD6275E9-B57A-4CCD-A2A4-672BAF202896.mov",
           GUAR=P("../ifood_insta/source/GUAR.mov"))
MUS = P("../ifood_insta/source/MUSICA.mp4"); MUS_S0 = 7.2 + 0.418         # 1ª batida da trilha em t = 0
OUT = P("../../entrega/guerreirosgrill_broll_costela_frango.mp4")
BEAT = 60 / 90.5
FILL = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
VF = {k: FILL for k in SRC}
VF["ROL"] = "crop=iw*0.75:ih*0.74:iw*0.125:0," + FILL + ",eq=saturation=0.94"   # tira a legenda queimada
# (batidas, fonte, início)
SHOTS = [(2, "E4K", 0.4), (2, "FER", 0.0), (2, "TROP", 12.4), (2, "GRADE", 19.0), (2, "GRADE", 6.6), (2, "E4K", 5.2),   # costela
         (2, "ROL", 0.0), (2, "ROL", 2.55), (2, "TENDA", 1.0), (2, "ROL", 4.65),                                         # frango
         (2, "GUAR", 0.1), (2, "GUAR", 1.6)]                                                                             # guarnição
END_B = 4
fi = lambda t: int(round(t * FPS))

def decode(src, st, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", SRC[src], "-frames:v", str(n + 2), "-vf",
                          f"fps={FPS},{VF[src]},format=rgb24", "-an", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    fr = list(np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3))
    while len(fr) < n: fr.append(fr[-1])
    return fr[:n]
def eo(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def back(t, s=1.6): t = min(1, max(0, t)) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2
KH = {}
def hblur(f, k):
    if k < 3: return f
    if k not in KH: KH[k] = np.full((1, k), 1 / k, np.float32)
    return cv2.filter2D(f, -1, KH[k], borderType=cv2.BORDER_REFLECT)

lg = Image.open(P("../historia/assets/logo_clean.png")).convert("RGBA"); lw = 520; lh = int(lg.height * lw / lg.width)
LOGO = np.array(lg.resize((lw, lh), Image.LANCZOS), np.float32)

os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", P("work/video.mp4")], stdin=subprocess.PIPE)
b = 0; g = 0; cuts = []; last = None
for nb, src, st in SHOTS:
    t0, t1 = b * BEAT, (b + nb) * BEAT; n = fi(t1) - fi(t0); cuts.append(fi(t0))
    for j, fr in enumerate(decode(src, st, n)):
        f = fr.astype(np.float32)
        z = 1.0 + 0.05 * j / n                                                    # aproximação lenta em cada plano
        f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        if j < 3 and g > 0: s = (3 - j) / 3; f = np.roll(hblur(f, int(70 * s) | 1), int(140 * s * s), axis=1)   # chicote leve
        if j >= n - 3 and b + nb < sum(x[0] for x in SHOTS): s = (j - n + 4) / 4; f = np.roll(hblur(f, int(70 * s) | 1), int(-140 * s * s), axis=1)
        last = f.copy(); enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); g += 1
    b += nb
T_END = (b + END_B) * BEAT; END0 = b * BEAT
bg = cv2.resize(cv2.GaussianBlur(cv2.resize(last, (W // 6, H // 6)), (0, 0), 4), (W, H)) * 0.30 + np.float32([20, 16, 12]) * 0.70
while g < fi(T_END):
    t = g / FPS; k = t - END0; f = bg.copy()
    s = 0.85 + 0.15 * back(k / 0.35); L = cv2.resize(LOGO, None, fx=s, fy=s); h, w = L.shape[:2]; x0, y0 = W // 2 - w // 2, 900 - h // 2
    a = L[..., 3:4] / 255 * min(1, k / 0.15); reg = f[y0:y0 + h, x0:x0 + w]; reg[:] = reg * (1 - a) + L[..., :3] * a
    if T_END - t < 0.5: f *= max(0, (T_END - t) / 0.5)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); g += 1
enc.stdin.close(); enc.wait()

# áudio: música gaúcha + whoosh suave nos cortes
def pcm(f, ss, t):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t), "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"],
                                        capture_output=True, check=True).stdout, np.int16).reshape(-1, 2).astype(np.float32) / 32768
N = int(T_END * SR); mus = pcm(MUS, MUS_S0, 14.6)
if len(mus) < N:                                                                 # emenda com cruzamento de 1 batida
    xf = int(BEAT * SR); out = np.zeros((N, 2), np.float32); pos = 0
    while pos < N:
        x = mus.copy(); x[-xf:] *= np.linspace(1, 0, xf)[:, None]
        if pos: x[:xf] *= np.linspace(0, 1, xf)[:, None]
        m = min(len(x), N - pos); out[pos:pos + m] += x[:m]; pos += len(x) - xf
    mus = out
mus = mus[:N]
wh = pcm(P("../ifood_zap/sfx/whooshfast.wav"), 0, 2); wh = wh / (np.abs(wh).max() + 1e-9) * 0.12
fx = np.zeros((N, 2), np.float32)
for c in cuts[1:] + [fi(END0)]:
    p0 = int((c / FPS - 0.12) * SR); m = min(len(wh), N - p0); fx[p0:p0 + m] += wh[:m]
mix = mus * 0.8 + fx; fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(P("work/audio.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video.mp4"), "-i", P("work/audio.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "9M", "-maxrate", "11M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-2:LRA=9", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print(OUT, round(T_END, 2))

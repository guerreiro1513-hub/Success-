#!/usr/bin/env python3
"""Rolete contínuo: todas as churrasqueiras emendadas como se fosse um plano só (a troca some dentro de um
chicote de câmera no mesmo sentido), sem letra e sem música — só o som real das churrasqueiras.
    CINE=1 python3 render_continuo.py   (1 cinematográfico, 2 cinematográfico forte)
"""
import os, subprocess
import numpy as np, cv2
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
SW, SH = 1188, 2112
CL = os.environ.get("CINE", "1")
OUT = P("../../entrega/guerreiros_rolete_continuo" + {"N": "_natural", "0": "", "1": "_cinematografico", "2": "_cinematografico_forte"}[CL] + ".mp4")
NAT = CL == "N"                                                   # natural: sem cor, sem grão, sem câmera lenta, sem fade, sem zoom andando
SPEED = 1.0 if NAT else 0.8
# (arquivo, início, fim na fonte, keyframes (t, cx, cy[, zoom extra]), zoom inicial, zoom final, sentido do chicote na saída)
SHOTS = [("IMG_2602", 0.05, 3.00, [(0.1, .28, .58), (1.0, .40, .56), (1.8, .50, .57), (2.22, .56, .60)], 1.30, 1.36, +1),
         ("IMG_2598", 0.05, 2.50, [(0.1, .63, .56), (0.8, .54, .56), (1.6, .42, .57), (2.4, .29, .61, 1.10)], 1.35, 1.40, -1),
         ("IMG_2596", 0.05, 2.60, [(0.1, .50, .60), (2.4, .55, .56)], 1.18, 1.25, -1),
         ("IMG_2600", 0.10, 2.25, [(0.1, .62, .48), (1.0, .52, .50), (2.2, .42, .51)], 1.20, 1.27, -1),
         ("IMG_2601", 0.90, 2.85, [(0.9, .50, .42)], 1.10, 1.18, 0)]
if NAT:                                                           # 1ª ordem enviada: 2596, 2602, 2598, 2600, 2601
    D = {sh[0]: sh for sh in SHOTS}
    SHOTS = [D[k][:5] + (D[k][4], D[k][6]) for k in ("IMG_2596", "IMG_2602", "IMG_2598", "IMG_2600")] + [D["IMG_2601"][:5] + (D["IMG_2601"][4], 0)]
WH = 7                                                            # quadros de chicote de cada lado da troca
DIST = 420                                                        # deslocamento máximo do chicote (px)

class Reader:
    def __init__(self, f):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", P(f"work/{f}_60.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx = -1; self.cur = None
    def get(self, t):
        want = int(round(t * 60))
        while self.idx < want:
            buf = self.p.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3: break
            self.cur = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3); self.idx += 1
        return self.cur
    def close(self): self.p.stdout.close(); self.p.kill()

def center(k, st):
    ts = [a[0] for a in k]
    return (float(np.interp(st, ts, [a[1] for a in k])), float(np.interp(st, ts, [a[2] for a in k])),
            float(np.interp(st, ts, [a[3] if len(a) > 3 else 1.0 for a in k])))

x = np.arange(256) / 255.0
LUT = (np.clip(0.5 + (x - 0.5) * 1.10, 0, 1) * 255).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.32 * np.clip(np.hypot((xx - W / 2) / (W * 0.6), (yy - H / 2) / (H * 0.6)) - 0.5, 0, 1) / 0.5)[..., None]
rng_ = np.random.default_rng(9); GRN = [cv2.GaussianBlur(rng_.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8) for _ in range(4)]
for g_ in GRN: g_ /= g_.std()
VIG2 = (1 - 0.18 * np.clip(np.hypot((xx - W / 2) / (W * 0.55), (yy - H / 2) / (H * 0.55)) - 0.45, 0, 1) / 0.55)[..., None]
VIG3 = (1 - 0.22 * np.clip(np.hypot((xx - W / 2) / (W * 0.5), (yy - H / 2) / (H * 0.5)) - 0.4, 0, 1) / 0.6)[..., None]
BAR = 110
def grade(f, j):
    if NAT: return f
    f = LUT[np.clip(f, 0, 255).astype(np.uint8)] * VIG
    if CL == "0": return f
    L = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
    f = f * (0.86 + 0.14 * L) - 6
    f += np.concatenate([-6 * (1 - L) + 5 * L, 0 * L, 8 * (1 - L) - 6 * L], axis=2)
    f *= VIG2
    if CL == "2":
        L2 = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
        f = f + np.concatenate([-8 * (1 - L2) + 7 * L2, -2 * (1 - L2), 10 * (1 - L2) - 9 * L2], axis=2)
        f = (f - 128) * 1.06 + 124
        f = f + cv2.GaussianBlur(np.clip(f - 175, 0, None), (0, 0), 18) * np.array([0.55, 0.30, 0.12], np.float32)
        f = f * VIG3 + (GRN[j % 4] * 6.0)[..., None]
        f[:BAR] = 0; f[H - BAR:] = 0
        return f
    return f + (GRN[j % 4] * 3.5)[..., None]
KH = {}
def mblur(f, k):
    if k < 3: return f
    if k not in KH: KH[k] = np.full((1, k), 1 / k, np.float32)
    return cv2.filter2D(f, -1, KH[k], borderType=cv2.BORDER_REFLECT)

os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", P(f"work/cont_{CL}.mp4")], stdin=subprocess.PIPE)
NS = [int(round((c - a) / SPEED * FPS)) for _, a, c, *_ in SHOTS]; TOT = sum(NS); g = 0; last = None; prev_dir = 0; T0 = []
for si, (f_, a, c, kf, z0, z1, d) in enumerate(SHOTS):
    rd = Reader(f_); n = NS[si]; T0.append(g / FPS)
    for j in range(n):
        st = a + j / FPS * SPEED
        im = rd.get(st).astype(np.float32); cx, cy, zm = center(kf, min(st, kf[-1][0]))
        s = max(W / SW, H / SH) * (z0 + (z1 - z0) * j / max(1, n - 1)) * zm
        ox = min(0, max(W - s * SW, W / 2 - s * SW * cx)); oy = min(0, max(H - s * SH, H / 2 - s * SH * cy))
        blur = 0
        if d and j >= n - WH:                                     # saída: acelera no sentido do giro
            e = ((j - (n - WH) + 1) / WH) ** 2; ox += d * DIST * e; blur = 260 * e
        if prev_dir and j < WH:                                   # entrada: continua o mesmo giro e freia
            e = (1 - j / WH) ** 2; ox -= prev_dir * DIST * e; blur = max(blur, 260 * e)
        fr = cv2.warpAffine(im, np.float32([[s, 0, ox], [0, s, oy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = mblur(fr, int(blur) | 1)
        if prev_dir and j < 2 and last is not None:               # 2 quadros de fusão: não existe corte seco
            w_ = (0.5, 0.2)[j]; fr = fr * (1 - w_) + last * w_
        if d and j == n - 1: last = fr.copy()
        out = grade(fr, g)
        k = 1.0 if NAT else min(1.0, g / 6, (TOT - 1 - g) / 15)                   # entra rápido, sai escurecendo
        enc.stdin.write(np.clip(out * max(0.0, k), 0, 255).astype(np.uint8).tobytes()); g += 1
    rd.close(); prev_dir = d
enc.stdin.close(); enc.wait()
T = TOT / FPS

# som real de cada churrasqueira, no mesmo trecho e na mesma velocidade, com fusões de 0,25 s nas trocas
N = int(T * SR); mix = np.zeros((N, 2), np.float32); PADS = 0.15
for (f_, a, c, *_), t0 in zip(SHOTS, T0):
    ss = max(0.0, a - PADS * SPEED); dur = (c - a) + 2 * PADS * SPEED
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", P(f"source/{f_}.mov"), "-vn", "-af", f"atempo={SPEED}",
                          "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x_ = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
    x_ = x_ / (np.sqrt(np.mean(x_ ** 2)) + 1e-9) * 0.08                          # mesmo volume entre as churrasqueiras
    st0 = int((t0 - (a - ss) / SPEED) * SR); fd = int(0.3 * SR)
    x_[:fd] *= np.sqrt(np.linspace(0, 1, fd))[:, None]; x_[-fd:] *= np.sqrt(np.linspace(1, 0, fd))[:, None]
    i0 = max(0, st0); x_ = x_[i0 - st0:]; m = min(len(x_), N - i0); mix[i0:i0 + m] += x_[:m]
fo = int((0.08 if NAT else 0.5) * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]; mix[:int(0.1 * SR)] *= np.linspace(0, 1, int(0.1 * SR))[:, None]
wavfile.write(P(f"work/cont_{CL}.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P(f"work/cont_{CL}.mp4"), "-i", P(f"work/cont_{CL}.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "12M", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                "-af", "highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT], check=True)
print(OUT, f"{T:.2f} s")

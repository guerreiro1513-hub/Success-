#!/usr/bin/env python3
"""Fabrício na estrada — reedição vertical (Reels). Tira a letra digitada pequena do vídeo original e refaz a letra
GRANDE, palavra por palavra, no mesmo tempo da digitação original; vídeo com cor de filme, grão, fundo desfocado,
tremida nas palavras fortes e cliques de máquina de escrever. Música: o cliente coloca pelo Instagram.   python3 render.py
"""
import os, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
SW, SH = 1076, 602
OUT = P("../../entrega/fabricio_estrada_reels.mp4")
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
if not os.path.exists(MONO): MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
RED = np.array([255, 70, 40], np.float32); WHITE = np.array([248, 244, 236], np.float32)

# frases (tempo de início e fim da digitação no vídeo original, medidos pelo cursor)
FR = [("I'm on the highway to hell", -1.0, -0.5, 0.0, 9.9),
      ("No stop signs, speed limit", 2.0, 5.2, 2.0, 9.9),
      ("Nobody's gonna slow me down", 6.2, 8.4, 6.2, 9.9),
      ("Like a wheel, gonna spin it", 10.0, 13.2, 10.0, 18.97),
      ("Nobody's gonna mess me around", 14.6, 16.8, 14.6, 18.97),
      ("Hey Satan", 18.6, 18.9, 18.6, 18.97)]
HOT = {"highway", "hell", "speed", "limit", "slow", "wheel", "spin", "mess", "satan"}
WORDS = []
for i, (txt, a, b, vis0, vis1) in enumerate(FR):
    ws = txt.split(); n = len(txt); pos = 0
    for w in ws:
        t = a + (b - a) * pos / n; pos += len(w) + 1
        WORDS.append(dict(w=w, t=t, line=i, hot=w.lower().strip(",.") in HOT, v1=vis1))

def font(sz): return ImageFont.truetype(MONO, sz)
_C = {}
def word_layer(w, sz, hot):
    k = (w, sz, hot)
    if k in _C: return _C[k]
    f = font(sz); a, d = f.getmetrics(); pad = 30; tw = int(f.getlength(w)) + 2
    m = Image.new("L", (tw + 2 * pad, a + d + 2 * pad), 0); ImageDraw.Draw(m).text((pad, pad), w, font=f, fill=255)
    A = np.array(m, np.float32) / 255
    G = cv2.GaussianBlur(A, (0, 0), sz * 0.18) * (0.9 if hot else 0.35)            # brilho (vermelho nas palavras fortes)
    S = np.roll(cv2.GaussianBlur(A, (0, 0), sz * 0.08), int(sz * 0.05), axis=0) * 0.7
    L = dict(A=A, G=G, S=S, w=tw, pad=pad, asc=a, rgb=(RED if hot else WHITE)); _C[k] = L; return L
def comp(f, L, x, yb, al, sc=1.0, dx=0):
    A, G, S = L["A"], L["G"], L["S"]
    if abs(sc - 1) > 1e-3: A, G, S = [cv2.resize(z, None, fx=sc, fy=sc) for z in (A, G, S)]
    h, w = A.shape; x0 = int(x - L["pad"] * sc + dx); y0 = int(yb - (L["asc"] + L["pad"]) * sc)
    xa, ya, xb, yb2 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb2 <= ya: return
    sl = (slice(ya - y0, yb2 - y0), slice(xa - x0, xb - x0)); reg = f[ya:yb2, xa:xb]
    reg *= (1 - S[sl] * al)[..., None]
    reg[:] = 255 - (255 - reg) * (1 - (G[sl] * al)[..., None] * L["rgb"] / 255)
    a = (A[sl] * al)[..., None]; reg[:] = reg * (1 - a) + L["rgb"] * a

# layout das frases: quebra para caber em 940 px, tamanho grande
SZ = 80
def layout_line(i):
    ws = [x for x in WORDS if x["line"] == i]; f = font(SZ); sp = f.getlength(" ")
    rows = [[]]; wid = 0
    for x in ws:
        lw = f.getlength(x["w"])
        if rows[-1] and wid + sp + lw > 940: rows.append([]); wid = 0
        rows[-1].append(x); wid += (sp if wid else 0) + lw
    out = []
    for r, row in enumerate(rows):
        x0 = 70
        for x in row: out.append((x, x0, r)); x0 += f.getlength(x["w"]) + sp
    return out, len(rows)
LAY = {i: layout_line(i) for i in range(len(FR))}

def text_block(f, t):
    """mostra as frases do bloco atual (estrofe), cada palavra entra no tempo dela; cursor piscando no fim."""
    vis = [i for i, (_, a, b, v0, v1) in enumerate(FR) if v0 - 0.01 <= t < v1]
    y = 290; lh = int(SZ * 1.18); last_xy = None
    for i in vis:
        items, nrows = LAY[i]
        for x, xx, r in items:
            if t < x["t"]: continue
            k = (t - x["t"]) / 0.12; L = word_layer(x["w"], SZ, x["hot"])
            sc = (1.35 - 0.35 * min(1, k)) if x["hot"] else 1.0
            shake = int(6 * math.sin(t * 90) * max(0, 1 - (t - x["t"]) / 0.25)) if x["hot"] else 0
            comp(f, L, xx, y + r * lh + SZ * 0.8, min(1, k * 2), sc, shake)
            last_xy = (xx + font(SZ).getlength(x["w"]) + 10, y + r * lh)
        y += nrows * lh + 14
    if last_xy and int(t * 2.2) % 2 == 0:                                           # cursor
        cv2.rectangle(f, (int(last_xy[0]), int(last_xy[1] + 10)), (int(last_xy[0] + SZ * 0.5), int(last_xy[1] + SZ * 0.95)), (248, 244, 236), -1)

# ---- vídeo -----------------------------------------------------------------------------------
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", P("source/IN.mov"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
SRC = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3); NF = len(SRC)
def clean(fr):
    """apaga a letra digitada pequena (texto branco sobre o teto escuro do carro)."""
    reg = fr[0:200, 520:1000].astype(np.int16); g = reg.mean(-1)
    m = ((g > 100) & (reg.max(-1) - reg.min(-1) < 45)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((7, 7), np.uint8)); M = np.zeros((SH, SW), np.uint8); M[0:200, 520:1000] = m
    return cv2.inpaint(np.ascontiguousarray(fr), M, 4, cv2.INPAINT_TELEA)
LUT = np.zeros((256, 3), np.float32)
for c in range(256):                                                                 # cor de filme: sombras frias, altas quentes
    v = c / 255; s = v * v * (3 - 2 * v); v2 = v * 0.72 + s * 0.28
    LUT[c] = [min(1, v2 * 1.03 + 0.02 * v), v2, max(0, v2 * 0.96 + 0.03 * (1 - v))]
LUT *= 255
rng = np.random.default_rng(3); GR = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.9) for _ in range(5)]
for gg in GR: gg /= gg.std()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - 0.45 * np.clip(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1))[..., None]
FW = W; FH = 800; FY = 960 - FH // 2 + 120                                  # quadro maior (corta um pouco das laterais)
hot_t = [x["t"] for x in WORDS if x["hot"] and x["t"] >= 0]
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", P("work/video.mp4")], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS; fr = clean(SRC[i])
    fr = LUT[fr, [0, 1, 2]].astype(np.float32)
    bg = cv2.resize(fr, (int(H * SW / SH), H)); ox = (bg.shape[1] - W) // 2; bg = bg[:, ox:ox + W]
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 6, H // 6)), (0, 0), 3); bg = cv2.resize(bg, (W, H)) * 0.42
    punch = max([max(0, 1 - (t - ht) / 0.35) for ht in hot_t if t >= ht] + [0])     # pulso nas palavras fortes
    z = 1.04 + 0.04 * t / (NF / FPS) + 0.03 * punch
    sc0 = FH / SH * z; fg = cv2.resize(fr, (int(SW * sc0), int(SH * sc0)), interpolation=cv2.INTER_LANCZOS4)
    cx = (fg.shape[1] - FW) // 2 + int(4 * math.sin(t * 1.7)); cy = (fg.shape[0] - FH) // 2 + int(3 * math.cos(t * 1.3))
    fg = cv2.filter2D(fg[cy:cy + FH, cx:cx + FW], -1, np.array([[0, -0.25, 0], [-0.25, 2, -0.25], [0, -0.25, 0]], np.float32))
    f = bg.copy(); f[FY:FY + FH] = fg
    sh_ = np.zeros((H,), np.float32); sh_[FY - 40:FY] = np.linspace(0, 0.6, 40); sh_[FY + FH:FY + FH + 40] = np.linspace(0.6, 0, 40)
    f *= (1 - sh_[:, None, None])
    f *= VIG
    f += (GR[i % 5] * 5.0)[..., None]
    if t < 0.5: f = f * (t / 0.5) + 255 * 0.0                                        # entra do preto
    if punch > 0.8: f = f * 0.85 + 255 * 0.15 * (punch - 0.8) / 0.2                    # flash curtinho nas palavras fortes
    text_block(f, t)
    if (NF - 1 - i) < 12: f *= (NF - 1 - i) / 12
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
T = NF / FPS

# ---- áudio: cliques de máquina de escrever em cada letra + impacto grave nas palavras fortes ----
N = int(T * SR); fx = np.zeros(N, np.float32); r2 = np.random.default_rng(1)
def click(t, g):
    p0 = int(t * SR); m = int(0.035 * SR)
    if p0 < 0 or p0 + m >= N: return
    k = np.arange(m) / SR; x = (r2.standard_normal(m) * np.exp(-k / 0.004) + np.sin(2 * np.pi * 2300 * k) * np.exp(-k / 0.006) * 0.6) * g
    fx[p0:p0 + m] += x.astype(np.float32)
for txt, a, b, v0, v1 in FR:
    if a < 0: continue
    for c in range(len(txt)):
        if txt[c] != " ": click(a + (b - a) * c / len(txt) + r2.uniform(-0.01, 0.01), 0.18 * r2.uniform(0.7, 1.0))
tt = np.arange(int(0.9 * SR)) / SR; BOOM = (np.sin(2 * np.pi * (46 + 50 * np.exp(-tt * 14)) * tt) * np.exp(-tt * 4)).astype(np.float32)
for ht in hot_t:
    p0 = int(ht * SR); m = min(len(BOOM), N - p0); fx[p0:p0 + m] += BOOM[:m] * 0.5
wavfile.write(P("work/audio.wav"), SR, (np.clip(fx, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video.mp4"), "-i", P("work/audio.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "10M", "-maxrate", "12M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print(OUT, round(T, 2))

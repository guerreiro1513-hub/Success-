#!/usr/bin/env python3
"""Rolete v2 — edit estético no estilo da referência: música da referência, letra em serifa palavra por palavra no
tempo do canto, câmera lenta (fontes 60 fps interpoladas), zoom na carne, e a troca acontece exatamente quando a
câmera vira pro lado (o próprio movimento acelerado vira a transição).   python3 render2.py
"""
import os, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
SW, SH = 1188, 2112
CL = os.environ.get("CINE", "0")                                  # 0 natural, 1 cinematográfico, 2 mais cinematográfico
OUT = P("../../entrega/guerreiros_rolete_9x16_v7" + {"0": "", "1": "_cinematografico", "2": "_cinematografico_forte"}[CL] + ".mp4")
PREV = [float(v) for v in os.environ["PREV"].split(",")] if os.environ.get("PREV") else None
FONT = P("assets/PlayfairDisplay-Bold.ttf")

# ordem enviada: 2596, 2602, 2598, 2600, 2601. (arquivo, início, fim útil antes da virada, fim da virada, t0, t1, centro y do zoom)
CINE = CL != "0"
# ordem: 2602 primeiro (troca pedida), 2596, 2598, 2600, 2601.
# (arquivo, início, fim útil = início da virada, fim da virada, t0, t1, centro x, centro y, zoom inicial, zoom final)
# centro do zoom segue a carne: lista de (tempo na fonte, cx, cy) — a câmera anda, então o recorte anda junto
# (tempo na fonte, cx, cy[, multiplicador de zoom]) — zoom médio: mostra a churrasqueira inteira sem o fundo
# ordem nova: 2602, 2598 (era o 3º), 2596, 2600, 2601. 1º corte adiantado pro grave em 4,65 s.
SHOTS = [("IMG_2602", 0.05, 2.22, 3.00, 0.00, 4.65, [(0.1, .28, .58), (1.0, .40, .56), (1.8, .50, .57), (2.22, .56, .60)], None, 1.30, 1.36),
         ("IMG_2598", 0.05, 2.40, 3.10, 4.65, 8.75, [(0.1, .63, .56), (0.8, .54, .56), (1.6, .42, .57), (2.4, .30, .58, 1.06)], None, 1.35, 1.40),
         ("IMG_2596", 0.05, 2.40, 2.95, 8.75, 14.00, [(0.1, .50, .60), (2.4, .55, .56)], None, 1.18, 1.25),
         ("IMG_2600", 0.10, 2.20, 2.80, 14.00, 19.00, [(0.1, .62, .48), (1.0, .52, .50), (2.2, .42, .51)], None, 1.20, 1.27),
         ("IMG_2601", 0.90, 2.90, None, 19.00, 24.00, [(0.9, .50, .42)], None, 1.10, 1.20)]
DIRS = {"IMG_2602": 1, "IMG_2596": -1, "IMG_2598": -1, "IMG_2600": -1}   # sentido em que a imagem corre na virada
def center(sh, st):
    k = sh[6]; ts = [a[0] for a in k]
    zm = float(np.interp(st, ts, [a[3] if len(a) > 3 else 1.0 for a in k]))
    return float(np.interp(st, ts, [a[1] for a in k])), float(np.interp(st, ts, [a[2] for a in k])), zm
T_END = 24.0
WHIP = 0.13                                                     # troca rápida, colada no início da virada                                                     # duração da virada acelerada no fim de cada plano

# letra (tempo em que cada palavra aparece, lido da referência)
LYR = [(0.50, [("STOP,", 0.50), ("WAIT", 1.25), ("A", 2.00), ("MINUTE", 2.25)]),
       (3.25, [("THE", 3.25), ("WAY", 3.30), ("YOU", 3.50), ("MOVE", 3.75), ("THAT,", 4.00), ("BOY", 4.25)]),
       (4.75, [("YOU", 4.75), ("DONE", 5.00), ("GOT", 5.25), ("MY", 5.75), ("HEART", 6.00)]),
       (7.25, [("ALL", 7.25), ("IN", 7.30), ("IT", 7.35)]),
       (8.75, [("AND", 8.75), ("I", 9.00), ("JUST", 9.25), ("WANNA", 9.50)]),
       (10.25, [("BE", 10.25), ("WITH", 10.75), ("YOU", 11.00), ("TONIGHT", 11.40)]),
       (12.50, [("BOY,", 12.50), ("PLEASE", 13.00)]),
       (14.00, [("I'M", 14.00), ("A", 14.25), ("PLAYER,", 14.50), ("YEAH,", 15.25), ("IT'S", 15.50), ("TRUE", 15.75)]),
       (16.50, [("BUT", 16.50), ("I", 16.75), ("CHANGED", 17.25), ("THE", 17.75), ("GAME", 18.00), ("FOR", 18.25), ("YOU", 18.50)]),
       (19.00, [("I", 19.00), ("WANNA", 19.25), ("SEE", 19.50), ("WHAT", 20.00), ("IT", 20.25), ("DO", 20.50)]),
       (21.25, [("CAN", 21.25), ("I", 21.40), ("BE", 22.00), ("FOR", 22.25), ("REAL?", 22.75)])]
SIDE = ["R", "L", "L", "L", "L", "L", "L", "L", "L", "L", "R"]

def whip(sh): return 0.10 if sh[0] == "IMG_2602" else WHIP           # 1ª virada mais seca
def src_time(sh, tl):
    f, a, b, c, t0, t1 = sh[:6]; L = t1 - t0; WHIP = whip(sh)
    if c is None: return a + (b - a) * tl / L                                   # último plano: só câmera lenta
    slow = L - WHIP
    if tl <= slow:
        return a + (b - a) * tl / slow
    k = (tl - slow) / WHIP; return b + (c - b) * k * k                          # a virada acelera até o corte

class Reader:
    def __init__(self, f):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", P(f"work/{f}_60.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx = -1; self.cur = None; self.prev = None
    def get(self, t):
        want = int(round(t * 60))
        while self.idx < want:
            buf = self.p.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3: break
            self.prev = self.cur; self.cur = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3); self.idx += 1
        return self.cur
    def close(self): self.p.stdout.close(); self.p.kill()

x = np.arange(256) / 255.0
LUT = (np.clip(0.5 + (x - 0.5) * 1.10, 0, 1) * 255).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.32 * np.clip(np.hypot((xx - W / 2) / (W * 0.6), (yy - H / 2) / (H * 0.6)) - 0.5, 0, 1) / 0.5)[..., None]
rng_ = np.random.default_rng(9); GRN = [cv2.GaussianBlur(rng_.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8) for _ in range(4)]
for g_ in GRN: g_ /= g_.std()
def cine(f, j):
    """look de filme: pretos mais densos, sombras levemente frias, altas quentes, vinheta forte, grão fino."""
    L = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
    f = f * (0.86 + 0.14 * L) - 6
    f += np.concatenate([-6 * (1 - L) + 5 * L, 0 * L, 8 * (1 - L) - 6 * L], axis=2)
    f *= (1 - 0.18 * np.clip(np.hypot((xx - W / 2) / (W * 0.55), (yy - H / 2) / (H * 0.55)) - 0.45, 0, 1) / 0.55)[..., None]
    if CL == "2":
        L2 = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
        f = f + np.concatenate([-8 * (1 - L2) + 7 * L2, -2 * (1 - L2), 10 * (1 - L2) - 9 * L2], axis=2)   # teal/laranja mais marcado
        f = (f - 128) * 1.06 + 124                                                                       # contraste extra
        hi = cv2.GaussianBlur(np.clip(f - 175, 0, None), (0, 0), 18)                                      # halação nas altas
        f = f + hi * np.array([0.55, 0.30, 0.12], np.float32)
        f *= (1 - 0.22 * np.clip(np.hypot((xx - W / 2) / (W * 0.5), (yy - H / 2) / (H * 0.5)) - 0.4, 0, 1) / 0.6)[..., None]
        f = f + (GRN[j % 4] * 6.0)[..., None]
        f[:BAR] = 0; f[H - BAR:] = 0                                                                     # faixas de cinema
        return f
    return f + (GRN[j % 4] * 3.5)[..., None]
BAR = 110
KH = {}
def mblur(f, k):
    if k < 3: return f
    if k not in KH: KH[k] = np.full((1, k), 1 / k, np.float32)
    return cv2.filter2D(f, -1, KH[k], borderType=cv2.BORDER_REFLECT)

def font(sz): return ImageFont.truetype(FONT, sz)
_M = {}
def wmask(w, sz):
    if (w, sz) in _M: return _M[(w, sz)]
    f = font(sz); a, d = f.getmetrics(); pad = 50; tw = int(f.getlength(w)) + 2
    m = Image.new("L", (tw + 2 * pad, a + d + 2 * pad), 0); ImageDraw.Draw(m).text((pad, pad), w, font=f, fill=255)
    A = np.array(m, np.float32) / 255; S = np.roll(cv2.GaussianBlur(A, (0, 0), 12), 6, axis=0) * 0.55
    _M[(w, sz)] = dict(A=A, S=S, pad=pad, asc=a, w=tw); return _M[(w, sz)]
def put(f, M, x, yb, al):
    A, S = M["A"], M["S"]; h, w = A.shape; x0 = int(x - M["pad"]); y0 = int(yb - M["asc"] - M["pad"])
    xa, ya, xb, yb2 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb2 <= ya: return
    sl = (slice(ya - y0, yb2 - y0), slice(xa - x0, xb - x0)); reg = f[ya:yb2, xa:xb]
    reg *= (1 - S[sl] * al)[..., None]; a = (A[sl] * al)[..., None]; reg[:] = reg * (1 - a) + 255 * a
# layout: linhas de até ~2 palavras, tamanho grande, encaixado como na referência
SZ = 104; LAYS = []
for (pt, words), side in zip(LYR, SIDE):
    f = font(SZ); sp = f.getlength(" ") * 0.7; rows = [[]]
    for w, t in words:
        cur = sum(f.getlength(x_[0]) for x_ in rows[-1]) + sp * len(rows[-1])
        if rows[-1] and (cur + f.getlength(w) > 820 or len(rows[-1]) >= 3): rows.append([])
        rows[-1].append((w, t))
    items = []
    for r, row in enumerate(rows):
        tw = sum(f.getlength(w) for w, _ in row) + sp * (len(row) - 1)
        x0 = 70 if side == "L" else W - 70 - tw; x0 += (r % 2) * (24 if side == "L" else -24)
        for w, t in row: items.append((wmask(w, SZ), x0, 262 + SZ * 0.85 + r * SZ * 0.88, t)); x0 += f.getlength(w) + sp
    LAYS.append((pt, items))
def draw_lyrics(f, t):
    for i, (pt, items) in enumerate(LAYS):
        end = LAYS[i + 1][0] if i + 1 < len(LAYS) else T_END - 0.6
        if not (pt <= t < end): continue
        for M, x_, yb, wt in items:
            if t >= wt: put(f, M, x_, yb, min(1, (t - wt) / 0.07))

os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", P(f"work/video2_{CL}.mp4")], stdin=subprocess.PIPE)
NF = int(round(T_END * FPS))
prev_sh = None; last_out = None
for sh in SHOTS:
    rd = Reader(sh[0]); n = int(round(sh[5] * FPS)) - int(round(sh[4] * FPS)); L = sh[5] - sh[4]
    for j in range(n):
        tl = j / FPS; t = sh[4] + tl
        st_ = src_time(sh, tl); im = rd.get(st_).astype(np.float32); cx, cy, zm = center(sh, min(st_, sh[2]))
        z = sh[8] + (sh[9] - sh[8]) * min(1, tl / L)                              # zoom na carne (esconde o fundo) + aproximação
        s = max(W / SW, H / SH) * z * zm
        ox = min(0, max(W - s * SW, W / 2 - s * SW * cx)); oy = min(0, max(H - s * SH, H / 2 - s * SH * cy))
        M = np.float32([[s, 0, ox], [0, s, oy]])
        LAND = 5
        if j < LAND and prev_sh is not None:                                     # chegada: continua o movimento da virada e freia
            e = (1 - j / LAND) ** 2; M[0, 2] += -DIRS[prev_sh[0]] * 300 * e
        f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        Wp = whip(sh)
        if sh[3] is not None and tl > L - Wp:                                   # virada: desfoque de movimento crescente
            k = (tl - (L - Wp)) / Wp; f = mblur(f, int(40 + 220 * k * k) | 1)
        if j < LAND and prev_sh is not None:                                     # entrada ainda borrada, desfoque some rápido
            f = mblur(f, int(200 * (1 - j / LAND) ** 2) | 1)
            if j == 0 and last_out is not None: f = 0.55 * f + 0.45 * last_out
        if sh[3] is not None and j == n - 1: last_out = f.copy()
        f = LUT[np.clip(f, 0, 255).astype(np.uint8)] * VIG
        if CINE: f = cine(f, j)
        draw_lyrics(f, t)
        if T_END - t < 0.6: f *= max(0, (T_END - t) / 0.6)
        if PREV is not None:
            if any(abs(t - p_) < 0.5 / FPS for p_ in PREV): cv2.imwrite(P(f"work/prev_{CL}_{t:05.2f}.jpg"), cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            continue
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    rd.close(); prev_sh = sh
enc.stdin.close(); enc.wait()
if PREV is not None: raise SystemExit

# música da referência (pedido do cliente) do início até 24 s
raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(T_END), "-i", P("source/REF.mp4"), "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
mus = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768; N = int(T_END * SR)
mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))[:N]; fo = int(0.8 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(P(f"work/audio2_{CL}.wav"), SR, (np.clip(mus, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P(f"work/video2_{CL}.mp4"), "-i", P(f"work/audio2_{CL}.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "12M", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True)
print(OUT, T_END)

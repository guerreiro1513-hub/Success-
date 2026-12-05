#!/usr/bin/env python3
"""Guerreiro's Grill — churrasco no rolete (brief "ROLE: Senior short-form video editor").
Câmera lenta com interpolação de movimento (fontes pré-convertidas a 60 fps em work/*_60.mp4), chicote pra esquerda
com RGB split nas trocas, push-in 100→106%, palavras em Playfair Display Bold na batida (80 BPM).
    python3 render.py            -> 9:16      ASPECT=45 python3 render.py  -> 4:5
"""
import os, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
AS45 = os.environ.get("ASPECT") == "45"
W, H = (1080, 1350) if AS45 else (1080, 1920)
FPS, SR = 30, 48000
SW, SH = 1188, 2112                                       # fontes pré-escaladas (110%) a 60 fps
OUT = P("../../entrega/guerreiros_rolete_" + ("4x5" if AS45 else "9x16") + "_v1.mp4")
FONT = P("assets/PlayfairDisplay-Bold.ttf")
YEL = np.array([0xF5, 0xC4, 0x00], np.float32); WHT = np.array([255, 255, 255], np.float32)
BEAT = 60 / 80

# ---- estrutura (tabela do brief). S3: IMG_2599 não foi enviado -> provisório com IMG_2602 (ver README) ----
# (arquivo, src_in, ramp (None = 70% o plano todo), src_out, t0, t1, crop extra)
SHOTS = [("IMG_2600", 0.15, 1.45, 2.65, 0.00, 3.30, 1.05),
         ("IMG_2598", 0.20, 1.20, 2.70, 3.10, 6.60, 1.00),
         ("IMG_2602", 0.20, 1.10, 1.70, 6.40, 9.40, 1.00),       # PROVISÓRIO no lugar de IMG_2599 (1.00/2.00/3.20)
         ("IMG_2596", 0.10, 1.30, 2.30, 9.20, 12.07, 1.00),
         ("IMG_2602", 1.40, 1.60, 2.80, 11.87, 15.40, 1.00),     # S5 começa depois do trecho usado no S3
         ("IMG_2601", 0.90, None, 2.90, 15.20, 18.06, 1.00)]
T_END = 18.06

def src_time(sh, tl):
    """tempo na fonte para um tempo tl (s) dentro do plano: 100% até a rampa, rampa 0,3 s até 60%, depois 60%."""
    f, a, r, b = sh[0], sh[1], sh[2], sh[3]
    if r is None: return min(b, a + 0.70 * tl)
    d1 = r - a
    if tl <= d1: return a + tl
    u = tl - d1
    if u <= 0.3:                                                    # velocidade 1 -> 0,6 com suavização (ease-in-out)
        s = u / 0.3; v_int = 0.3 * (s - 0.4 * (s - math.sin(math.pi * s) / math.pi))
        return min(b, r + v_int)
    return min(b, r + 0.3 * 0.8 + 0.6 * (u - 0.3))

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

# cor: contraste +12, altas −10, sombras −8, saturação +3 (sem mudar tom)
x = np.arange(256) / 255.0
curve = np.clip(0.5 + (x - 0.5) * 1.12, 0, 1)
curve = curve - 0.10 * np.clip((curve - 0.6) / 0.4, 0, 1) ** 1.5 * 0.6 - 0.08 * np.clip((0.35 - curve) / 0.35, 0, 1) * 0.5
LUT = (np.clip(curve, 0, 1) * 255).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.20 * np.clip(np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.62)) - 0.55, 0, 1) / 0.45)[..., None]
def grade(f):
    f = LUT[f.astype(np.uint8)]
    L = f @ np.array([0.299, 0.587, 0.114], np.float32); f = L[..., None] + (f - L[..., None]) * 1.03
    return f * VIG

def frame_of(sh, rd, tl, dur):
    st = src_time(sh, tl); im = rd.get(st).astype(np.float32)
    z = sh[6] * (1.0 + 0.06 * min(1, tl / dur))                         # push-in 100 -> 106% (+ crop de 105% no S1)
    s = max(W / SW, H / SH) * z
    M = np.float32([[s, 0, W / 2 - s * SW / 2], [0, s, H / 2 - s * SH / 2]])
    return grade(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))

KH = {}
def mblur(f, k):
    if k < 3: return f
    if k not in KH: KH[k] = np.full((1, k), 1 / k, np.float32)
    return cv2.filter2D(f, -1, KH[k], borderType=cv2.BORDER_REFLECT)
def rgb_split(f, px=6):
    o = f.copy(); o[..., 0] = np.roll(f[..., 0], -px, axis=1); o[..., 2] = np.roll(f[..., 2], px, axis=1); return o

# ---- textos ----------------------------------------------------------------------------------
TX = [  # (t0, t1, linhas [[palavras]], alinhamento, palavra amarela)
    (0.30, 2.90, [["CHURRASCO"], ["NO", "ROLETE"]], "L", None),
    (3.50, 6.20, [["COSTELA"], ["NA", "BRASA"]], "R", None),
    (6.70, 9.10, [["DIRETO", "DA"], ["CHURRASQUEIRA"]], "L", None),
    (9.50, 11.80, [["PANCETA"]], "R", None),
    (12.20, 15.00, [["EM", "CUIABÁ"]], "L", None),
    (16.00, 18.06, [["GUERREIRO'S"], ["GRILL"]], "R", "GRILL")]
TOP = int(0.156 * H) if not AS45 else int(0.11 * H)                     # 300 px no 9:16
def font(sz): return ImageFont.truetype(FONT, sz)
def word_mask(w, sz):
    f = font(sz); a, d = f.getmetrics(); pad = 50; tw = int(f.getlength(w)) + 2
    m = Image.new("L", (tw + 2 * pad, a + d + 2 * pad), 0); ImageDraw.Draw(m).text((pad, pad), w, font=f, fill=255)
    A = np.array(m, np.float32) / 255
    S = np.roll(cv2.GaussianBlur(A, (0, 0), 12), 6, axis=0) * 0.55       # sombra 0 / 6 px / 24 px / 55%
    return dict(A=A, S=S, pad=pad, asc=a, w=tw)
PH = []
for t0, t1, lines, al, hl in TX:
    nl = len(lines); sz = 150 if (nl == 1 and len(lines[0]) == 1) else (110 if nl > 1 else 150)
    while max(font(sz).getlength(" ".join(l)) for l in lines) > 860: sz -= 4
    lh = sz * 0.9; f = font(sz); sp = f.getlength(" "); items = []; k = 0
    for li, ln in enumerate(lines):
        tw = f.getlength(" ".join(ln)); x0 = 60 if al == "L" else W - 60 - tw
        for w in ln:
            items.append(dict(m=word_mask(w, sz), x=x0, yb=TOP + sz * 0.85 + li * lh, t=t0 + k * BEAT / 2, hl=(w == hl))); x0 += f.getlength(w) + sp; k += 1
    PH.append(dict(t0=t0, t1=t1, items=items))
HANDLE = word_mask("@guerreirosgrill", 60)
HANDLE_Y = (1480 if not AS45 else int(H * 0.78))
def put(f, M, x, yb, al, col):
    A, S = M["A"], M["S"]; h, w = A.shape; x0 = int(x - M["pad"]); y0 = int(yb - M["asc"] - M["pad"])
    xa, ya, xb, yb2 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb2 <= ya: return
    sl = (slice(ya - y0, yb2 - y0), slice(xa - x0, xb - x0)); reg = f[ya:yb2, xa:xb]
    reg *= (1 - S[sl] * al)[..., None]; a = (A[sl] * al)[..., None]; reg[:] = reg * (1 - a) + col * a
def draw_text(f, t):
    for ph in PH:
        if not (ph["t0"] - 0.01 <= t <= ph["t1"] + 0.11): continue
        out = 1.0 if t <= ph["t1"] - 0.1 else max(0, (ph["t1"] - t) / 0.1)   # sai em 3 quadros
        for it in ph["items"]:
            if t < it["t"]: continue
            al = min(1, (t - it["t"]) / 0.1) * out                            # entra em 3 quadros
            put(f, it["m"], it["x"], it["yb"], al, YEL if it["hl"] else WHT)
        if ph is PH[-1] and t >= ph["t0"] + BEAT:
            al = min(1, (t - ph["t0"] - BEAT) / 0.1) * out
            put(f, HANDLE, W - 60 - HANDLE["w"], HANDLE_Y, al, WHT)

# ---- render ----------------------------------------------------------------------------------
os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", P("work/video.mp4")], stdin=subprocess.PIPE)
readers = {}
NF = int(round(T_END * FPS)); last_hold = None
for g in range(NF):
    t = g / FPS
    act = [i for i, s in enumerate(SHOTS) if s[4] - 1e-6 <= t < s[5]]
    def render_shot(i):
        s = SHOTS[i]
        key = (i,)
        if key not in readers: readers[key] = Reader(s[0])
        return frame_of(s, readers[key], t - s[4], s[5] - s[4])
    if len(act) == 1:
        f = render_shot(act[0])
    else:                                                                 # sobreposição de 6 quadros: chicote pra esquerda
        a_, b_ = act[0], act[1]; o0 = SHOTS[b_][4]; o1 = SHOTS[a_][5]; k = (t - o0) / (o1 - o0)   # 0..1
        fa = render_shot(a_); fb = render_shot(b_)
        sh = int(W * 0.9 * k) if k < 0.5 else int(-W * 0.9 * (1 - k))
        blur = int(180 * (1 - abs(k - 0.5) * 2) + 40) | 1
        src = fa if k < 0.5 else fb
        f = np.roll(mblur(src, blur), -sh if k < 0.5 else -sh, axis=1)
        f = rgb_split(f, 6)
    draw_text(f, t)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
for r in readers.values(): r.close()
enc.stdin.close(); enc.wait()

# ---- áudio: som original mudo; whoosh suave (sintetizado aqui) em cada troca. Música: o cliente coloca (licenciada). ----
N = int(T_END * SR); fx = np.zeros(N, np.float32); rg = np.random.default_rng(4)
for i in range(1, len(SHOTS)):
    c = (SHOTS[i][4] + SHOTS[i - 1][5]) / 2; m = int(0.5 * SR); tt = np.arange(m) / SR
    sp = np.fft.rfft(rg.standard_normal(m)); fr = np.fft.rfftfreq(m, 1 / SR); sp *= np.exp(-((fr - 1400) / 1100) ** 2)
    w = np.fft.irfft(sp, m); w = w / np.abs(w).max() * np.sin(np.pi * tt / tt[-1]) ** 2 * 0.12
    p0 = int((c - 0.25) * SR); fx[p0:p0 + m] += w[: N - p0]
wavfile.write(P("work/audio.wav"), SR, (np.clip(fx, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video.mp4"), "-i", P("work/audio.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "12M", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-movflags", "+faststart", OUT], check=True)
print(OUT, T_END)

#!/usr/bin/env python3
"""Anúncio de b-roll: costela, frango e guarnições, cortes na batida da música gaúcha (90,5 BPM), texto animado com
som de digitação e final 'Peça pelo iFood / LINK ABAIXO'. 1080x1920, 30 fps.   python3 render2.py
"""
import os, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
U = "/root/.claude/uploads/b40f8901-e5bb-5f5b-bb95-5ed3a8f04463/"
SRC = dict(E4K=P("../historia/source/HOJE_E.mov"), FER=P("../ifood_insta/source/FER.mov"), GRADE=P("../historia/source/HOJE_K.mov"),
           BC=P("source/BC2E.mov"), F07=P("source/F07.mov"), TENDA=U + "5954a3a1-copy_CD6275E9-B57A-4CCD-A2A4-672BAF202896.mov",
           GUAR=P("../ifood_insta/source/GUAR.mov"))
MUS = P("../ifood_insta/source/MUSICA.mp4"); MUS_S0 = 7.2 + 0.418
OUT = P("../../entrega/guerreirosgrill_anuncio_costela_frango.mp4")
BEAT = 60 / 90.5
FILL = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},cas=0.35"
GOLD = np.array([232, 178, 58], np.float32); GOLD2 = np.array([255, 214, 120], np.float32); WHITE = np.array([255, 255, 255], np.float32)
F_BIG = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; F_IT = P("../tour3/assets/fonts/Montserrat-Italic.ttf")
# (batidas, fonte, início, apaga selo @)
SHOTS = [(4, "E4K", 0.4, 0), (4, "BC", 13.1, 0), (4, "GRADE", 19.0, 0),          # costela
         (4, "BC", 5.6, 0), (4, "BC", 8.6, 0), (4, "TENDA", 0.4, 0),              # frango
         (4, "GUAR", 0.0, 0)]                                                     # guarnições
END_B = 6
# textos: (batida de entrada, batida de saída, [(palavra, grande?)])
TXT = [(0.0, 11.6, [("COSTELA", 1), ("no rolete", 0)]),
       (12.0, 23.6, [("FRANGO", 1), ("assado na brasa", 0)]),
       (24.0, 27.8, [("e todas as", 0), ("GUARNIÇÕES", 1)])]
fi = lambda t: int(round(t * FPS))
def eo(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(1, max(0, t)) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2

def layer(text, font, size, var=None, track=0.0):
    f = ImageFont.truetype(font, size)
    if var: f.set_variation_by_axes([var])
    a, d = f.getmetrics(); pad = 40; tw = int(sum(f.getlength(c) for c in text) + track * (len(text) - 1)) + 2
    m = Image.new("L", (tw + 2 * pad, a + d + 2 * pad), 0); dr = ImageDraw.Draw(m); x = pad
    for c in text: dr.text((x, pad), c, font=f, fill=255); x += f.getlength(c) + track
    A = np.array(m, np.float32) / 255
    S = np.maximum(np.roll(cv2.GaussianBlur(A, (0, 0), size * 0.08), int(size * 0.04), axis=0) * 0.8,
                   cv2.GaussianBlur(cv2.dilate(A, np.ones((5, 5), np.uint8)), (0, 0), 2) * 0.6)
    return dict(A=A, S=S, w=A.shape[1], h=A.shape[0])
def put(f, L, cx, cy, al, sc=1.0, gold=False, chroma=0.0):
    A, S = L["A"], L["S"]
    if abs(sc - 1) > 1e-3: A = cv2.resize(A, None, fx=sc, fy=sc); S = cv2.resize(S, None, fx=sc, fy=sc)
    h, w = A.shape; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return
    sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0)); reg = f[ya:yb, xa:xb]
    reg *= (1 - S[sl] * al)[..., None]
    if chroma > 0.5:
        for sh, col in ((int(chroma), np.array([255, 30, 60], np.float32)), (-int(chroma), np.array([40, 140, 255], np.float32))):
            As = np.roll(A, sh, axis=1)[sl] * al * 0.5; reg[:] = reg * (1 - As[..., None]) + col * As[..., None]
    if gold:
        yy = np.linspace(0, 1, h)[:, None, None][sl[0]]; rgb = GOLD2 * (1 - yy) + GOLD * yy
    else: rgb = WHITE
    a = (A[sl] * al)[..., None]; reg[:] = reg * (1 - a) + rgb * a

LAY = []
for b0, b1, words in TXT:
    items = []
    for w, big in words:
        if big:
            size = 170
            while True:
                L = layer(w, F_BIG, size, None, -size * 0.03)
                if L["w"] - 80 <= 960: break
                size -= 6
        else: L = layer(w, F_IT, 70, 600)
        items.append((L, big))
    LAY.append((b0, b1, items))
def draw_text(f, t):
    for i, (b0, b1, items) in enumerate(LAY):
        t0, t1 = b0 * BEAT, b1 * BEAT
        if not (t0 <= t <= t1 + 0.15): continue
        out = 1 if t <= t1 else 1 - eo((t - t1) / 0.15)
        y = 300
        for j, (L, big) in enumerate(items):
            k = (t - t0 - j * BEAT * 0.5) / 0.16
            if k <= 0: y += L["h"] * (0.62 if big else 0.55); continue
            sc = (1.35 - 0.35 * back(k)) if big else (1.06 - 0.06 * eo(k))
            put(f, L, W / 2, y + L["h"] * 0.3, min(1, k * 2) * out, sc, gold=big, chroma=(20 * (1 - eo(k)) if big else 0))
            y += L["h"] * (0.62 if big else 0.55)
WORD_T = [(b0 * BEAT + j * BEAT * 0.5, big) for b0, b1, items in LAY for j, (L, big) in enumerate(items)]

def decode(src, st, n, wm):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", SRC[src], "-frames:v", str(n + 2), "-vf",
                          f"fps={FPS},{FILL},format=rgb24", "-an", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    fr = list(np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3))
    while len(fr) < n: fr.append(fr[-1])
    fr = fr[:n]
    if wm:                                                                       # apaga o selo @guerreirosgrill gravado no vídeo
        MK = np.zeros((H, W), np.uint8); cv2.circle(MK, (968, 504), 40, 255, -1); cv2.rectangle(MK, (752, 560), (1012, 608), 255, -1)
        fr = [cv2.inpaint(np.ascontiguousarray(x), MK, 5, cv2.INPAINT_TELEA) for x in fr]
    return fr
KH = {}
def hblur(f, k):
    if k < 3: return f
    if k not in KH: KH[k] = np.full((1, k), 1 / k, np.float32)
    return cv2.filter2D(f, -1, KH[k], borderType=cv2.BORDER_REFLECT)

def link_pill():
    pw, ph_ = 600, 124; img = Image.new("RGBA", (pw + 120, ph_ + 120), (0, 0, 0, 0))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).rounded_rectangle((60, 60, 60 + pw, 60 + ph_), 62, fill=(255, 196, 70, 200))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(26)))
    grad = Image.new("RGBA", (pw, ph_)); gp = grad.load()
    for yy in range(ph_):
        c = tuple(int(a * (1 - yy / ph_) + b * (yy / ph_)) for a, b in zip((255, 222, 128), (226, 160, 40))) + (255,)
        for xx in range(pw): gp[xx, yy] = c
    m = Image.new("L", (pw, ph_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph_ - 1), 62, fill=255); img.paste(grad, (60, 60), m)
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle((64, 64, 56 + pw, 64 + ph_ * 0.42), 56, fill=(255, 255, 255, 46))
    img = Image.alpha_composite(img, hl); d = ImageDraw.Draw(img)
    f_ = ImageFont.truetype(F_BIG, 62); txt = "LINK ABAIXO"; tw_ = f_.getlength(txt); x0 = 60 + (pw - tw_ - 66) / 2
    d.text((x0, 60 + ph_ / 2 - 38), txt, font=f_, fill=(28, 18, 6, 255)); ax = x0 + tw_ + 28; ay = 60 + ph_ / 2
    d.line((ax + 19, ay - 24, ax + 19, ay + 16), fill=(28, 18, 6, 255), width=10); d.polygon([(ax, ay + 4), (ax + 38, ay + 4), (ax + 19, ay + 30)], fill=(28, 18, 6, 255))
    return np.array(img, np.float32)
def paste(f, L, x0, y0, al):
    h, w = L.shape[:2]; xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return
    s = L[ya - y0:yb - y0, xa - x0:xb - x0]; a = s[..., 3:4] / 255 * al; reg = f[ya:yb, xa:xb]; reg[:] = reg * (1 - a) + s[..., :3] * a
LINKP = link_pill()
lg = Image.open(P("../historia/assets/logo_clean.png")).convert("RGBA"); lw = 440; lh = int(lg.height * lw / lg.width)
LOGO = np.array(lg.resize((lw, lh), Image.LANCZOS), np.float32)
lgs = np.array(lg.resize((120, int(lg.height * 120 / lg.width)), Image.LANCZOS), np.float32)
E1 = layer("Sábado, domingo e feriado", F_BIG, 56, None, -1); E2 = layer("PEÇA PELO IFOOD", F_BIG, 116, None, -3)

os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", P("work/video2.mp4")], stdin=subprocess.PIPE)
b = 0; g = 0; cuts = []; last = None; TOTB = sum(x[0] for x in SHOTS)
for nb, src, st, wm in SHOTS:
    t0, t1 = b * BEAT, (b + nb) * BEAT; n = fi(t1) - fi(t0); cuts.append(t0)
    for j, fr in enumerate(decode(src, st, n, wm)):
        t = g / FPS; f = fr.astype(np.float32)
        f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1.0 + 0.07 * j / n), (W, H), borderMode=cv2.BORDER_REFLECT)
        if j < 3 and g > 0: s = (3 - j) / 3; f = np.roll(hblur(f, int(70 * s) | 1), int(140 * s * s), axis=1)
        if j >= n - 3 and b + nb < TOTB: s = (j - n + 4) / 4; f = np.roll(hblur(f, int(70 * s) | 1), int(-140 * s * s), axis=1)
        draw_text(f, t)
        paste(f, lgs, W - 60 - 120, H - 380 - lgs.shape[0], 0.7)
        last = f.copy(); enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); g += 1
    b += nb
END0 = b * BEAT; T_END = (b + END_B) * BEAT
bg = cv2.resize(cv2.GaussianBlur(cv2.resize(last, (W // 6, H // 6)), (0, 0), 4), (W, H)) * 0.32 + np.float32([20, 16, 12]) * 0.68
while g < fi(T_END):
    t = g / FPS; k = t - END0; f = bg.copy()
    s = 0.85 + 0.15 * back(k / 0.3); L = cv2.resize(LOGO, None, fx=s, fy=s); paste(f, L, W // 2 - L.shape[1] // 2, 620 - L.shape[0] // 2, min(1, k / 0.15))
    for L_, y, dl, gold in ((E1, 980, 0.25, False), (E2, 1090, 0.45, True)):
        kk = (k - dl) / 0.16
        if kk > 0: put(f, L_, W / 2, y, min(1, kk * 2), 1.3 - 0.3 * back(kk), gold=gold, chroma=(18 * (1 - eo(kk)) if gold else 0))
    kp = (k - 0.8) / 0.18
    if kp > 0:
        sp = (1.25 - 0.25 * back(kp)) * (1 + 0.03 * math.sin(k * 6)); Lp = cv2.resize(LINKP, None, fx=sp, fy=sp)
        paste(f, Lp, int(W / 2 - Lp.shape[1] / 2), int(1300 + 8 * abs(math.sin(k * 3.2)) - Lp.shape[0] / 2), min(1, kp * 2))
    if g - fi(END0) < 3: f = f * 0.4 + 255 * 0.6 * (1 - (g - fi(END0)) / 3)
    if T_END - t < 0.4: f *= max(0, (T_END - t) / 0.4)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); g += 1
enc.stdin.close(); enc.wait()

def pcm(f, ss, t, ch=2):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t), "-i", f, "-vn", "-ac", str(ch), "-ar", str(SR), "-f", "s16le", "-"],
                                        capture_output=True, check=True).stdout, np.int16).reshape(-1, ch).astype(np.float32) / 32768
N = int(T_END * SR); mus = pcm(MUS, MUS_S0, 14.6)
xf = int(BEAT * SR); out = np.zeros((N, 2), np.float32); pos = 0
while pos < N:
    x = mus.copy(); x[-xf:] *= np.linspace(1, 0, xf)[:, None]
    if pos: x[:xf] *= np.linspace(0, 1, xf)[:, None]
    m = min(len(x), N - pos); out[pos:pos + m] += x[:m]; pos += len(x) - xf
mus = out
def sfx(n): x = pcm(P(f"../ifood_zap/sfx/{n}.wav"), 0, 3); return x / (np.abs(x).max() + 1e-9)
WH, DG = sfx("whooshfast"), sfx("digits")
fx = np.zeros((N, 2), np.float32)
def add(x, t, gain, maxlen=None):
    x = x[: int(maxlen * SR) if maxlen else None]; p0 = max(0, int(t * SR)); m = min(len(x), N - p0); fx[p0:p0 + m] += x[:m] * gain
tt = np.arange(int(1.0 * SR)) / SR; BOOM = (np.sin(2 * np.pi * (48 + 50 * np.exp(-tt * 14)) * tt) * np.exp(-tt * 3.8)).astype(np.float32)[:, None]
for c in cuts[1:] + [END0]: add(WH, c - 0.12, 0.10)
WL = sfx("whooshlow")
POP = (np.sin(2 * np.pi * np.cumsum(np.linspace(950, 420, int(0.07 * SR))) / SR) * np.exp(-np.arange(int(0.07 * SR)) / (0.018 * SR))).astype(np.float32)[:, None]
POP = np.repeat(POP, 2, 1)
for t, big in WORD_T:                                                            # entrada do texto: swoosh + impacto suave / pop leve
    if big: add(WL, t - 0.18, 0.22, 0.6); add(np.repeat(BOOM, 2, 1), t, 0.22)
    else: add(POP, t, 0.16)
tt = np.arange(int(1.0 * SR)) / SR; BOOM = (np.sin(2 * np.pi * (48 + 50 * np.exp(-tt * 14)) * tt) * np.exp(-tt * 3.8)).astype(np.float32)[:, None]
for t in (0.0, END0): add(np.repeat(BOOM, 2, 1), t, 0.35)
add(POP, END0 + 0.25, 0.16); add(WL, END0 + 0.27, 0.2, 0.6); add(POP, END0 + 0.8, 0.16)
mix = mus * 0.8 + fx; fo = int(0.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(P("work/audio2.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video2.mp4"), "-i", P("work/audio2.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", "12M", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-2:LRA=9", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print(OUT, round(T_END, 2))

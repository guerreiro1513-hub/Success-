#!/usr/bin/env python3
"""Evento no Guerreiros Grill — rascunho 1 (faltam vídeos de comida que o cliente vai mandar).
V1 gancho (fala do Fabrício, ruído de fundo reduzido) → V2 carvão ⇢ V3 churrasqueira → V4 espeto ⇢ V5 grelha.
Cor natural do iPhone. Trocas escondidas num chicote de câmera no sentido do movimento de cada plano.
    python3 render.py
"""
import os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); P = lambda p: os.path.join(ROOT, p)
W, H, FPS, SR = 1080, 1920, 30, 48000
OUT = P("../../entrega/guerreirosgrill_evento_v3.mp4")
FONT = P("assets/Poppins-Black.ttf")
# (arquivo, início, fim, zoom, chicote de saída (dx, dy) = sentido em que a imagem corre)
SHOTS = [("V1_IMG_2707", 0.00, 2.99, 1.00, (-1, 0)),
         ("V2_IMG_2690", 0.25, 2.60, 1.05, (1, 1)),      # carvão → churrasqueira entra correndo pra direita/baixo (igual ao V3)
         ("V3_IMG_2711", 0.00, 3.85, 1.00, (0, -1)),     # termina subindo
         ("V4_IMG_2695", 0.00, 3.62, 1.00, (-1, 0)),     # espeto → grelha entra correndo pra esquerda (igual ao V5)
         ("V5_IMG_2710", 0.00, 3.55, 1.00, (-1, 0)),
         ("V6", 0.00, 9.60, 1.00, (1, 0)),                     # rechaud de carne (orbita) → buffet entra correndo pra direita (igual ao V7)
         ("V7", 0.00, 11.40, 1.00, None)]                      # buffet; corta antes da lata/placa de cerveja (marca de terceiro)
SPD = {"V6": 1.7, "V7": 1.7}                                  # V6/V7 são longos e lentos: acelera um pouco
# V6/V7 chegaram em 464x832: limpa compressão, amplia com lanczos e devolve nitidez (não inventa detalhe)
ENH = {"V6": "hqdn3d=2:2:6:6,", "V7": "hqdn3d=2:2:6:6,"}
SHARP = {"V6": ",cas=0.7,unsharp=5:5:0.5", "V7": ",cas=0.7,unsharp=5:5:0.5"}
WH, DIST = 6, 380

def frames(f, a, b):
    sp = SPD.get(f, 1.0)
    vf = f"{ENH.get(f, '')}setpts=PTS/{sp},scale={W}:{H}:flags=lanczos{SHARP.get(f, '')},fps={FPS}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", P(f"source/{f}.mov"),
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
KH = {}
def dblur(f, k, d):
    k = int(k) | 1
    if k < 3: return f
    key = (k, d)
    if key not in KH:
        K = np.zeros((k, k), np.float32); c = k // 2; n = np.hypot(*d); ux, uy = d[0] / n, d[1] / n
        for t in np.linspace(-c, c, k * 2): K[int(round(c + uy * t)), int(round(c + ux * t))] = 1
        KH[key] = K / K.sum()
    return cv2.filter2D(f, -1, KH[key], borderType=cv2.BORDER_REFLECT)

# legenda: "Evento é no" (serifa itálica) / "GUERREIROS GRILL" (sans forte, GRILL amarelo), palavra por palavra no tempo da fala
FI = ImageFont.truetype(P("assets/PlayfairDisplay-Italic.ttf"), 70); FB = ImageFont.truetype(P("assets/InterTight-700.ttf"), 84)
WORDS = [("Evento", FI, (255, 255, 255), 0.00, 0), ("é", FI, (255, 255, 255), 0.42, 0), ("no", FI, (255, 255, 255), 0.62, 0),
         ("GUERREIROS", FB, (255, 255, 255), 1.56, 1), ("GRILL", FB, (245, 196, 0), 2.18, 1)]
LINE_Y = [1420, 1515]                                             # topo de cada linha (no peito/avental dele)
def build_words():
    out = []
    for li in (0, 1):
        ws = [w for w in WORDS if w[4] == li]; sp = ws[0][1].getlength(" ") * (0.9 if li == 0 else 1.0)
        tw = sum(w[1].getlength(w[0]) for w in ws) + sp * (len(ws) - 1); x = (W - tw) / 2
        for txt, f, col, t, _ in ws:
            a_, d_ = f.getmetrics(); pad = 30; im = Image.new("L", (int(f.getlength(txt)) + 2 * pad, a_ + d_ + 2 * pad), 0)
            ImageDraw.Draw(im).text((pad, pad), txt, font=f, fill=255); A = np.array(im, np.float32) / 255
            S = np.clip(cv2.GaussianBlur(A, (0, 0), 7) * 1.1 + cv2.GaussianBlur(A, (0, 0), 22) * 0.5, 0, 0.9)
            out.append(dict(A=A, S=S, col=np.array(col, np.float32), x=int(x - pad), y=int(LINE_Y[li] - pad), t=t)); x += f.getlength(txt) + sp
    return out
WD = build_words(); V1_END = 2.99
def hook(f, t):
    for w in WD:
        k = 1.0 if w["t"] == 0 else np.clip((t - w["t"]) / 0.16, 0, 1)
        k *= np.clip((V1_END - 0.05 - t) / 0.12, 0, 1)                   # some antes do chicote
        if k <= 0: continue
        e = 1 - (1 - k) ** 3; A, S = w["A"], w["S"]; h, wd = A.shape; y = w["y"] + int(14 * (1 - e)); x = w["x"]
        reg = f[y + 5:y + 5 + h, x:x + wd]; reg *= (1 - S[:reg.shape[0], :reg.shape[1]] * e)[..., None]
        reg = f[y:y + h, x:x + wd]; a = (A * e)[..., None]; reg[:] = reg * (1 - a) + w["col"] * a
def v1_zoom(t):                                                   # aproximação lenta + "soco" quando entra GUERREIROS GRILL
    z = 1.0 + 0.05 * t / V1_END
    if t > 1.56: k = min(1, (t - 1.56) / 0.22); z += 0.07 * (1 - (1 - k) ** 3)
    return z

os.makedirs(P("work"), exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", P("work/video.mp4")], stdin=subprocess.PIPE)
g = 0; last = None; prev = None; T0 = []
for si, (f_, a, b, z, d) in enumerate(SHOTS):
    fr = frames(f_, a, b); n = len(fr); T0.append(g / FPS)
    for j in range(n):
        im = fr[j].astype(np.float32); ox = oy = 0.0; bl = 0; bd = (1, 0)
        if d and j >= n - WH:
            e = ((j - (n - WH) + 1) / WH) ** 2; ox += d[0] * DIST * e; oy += d[1] * DIST * e; bl = 240 * e; bd = d
        if prev and j < WH:
            e = (1 - j / WH) ** 2; ox -= prev[0] * DIST * e; oy -= prev[1] * DIST * e
            if 240 * e > bl: bl = 240 * e; bd = prev
        if si == 0: z = v1_zoom(j / FPS)
        if z != 1 or ox or oy:
            cx_, cy_ = (W * 0.60, H * 0.36) if si == 0 else (W / 2, H / 2)      # V1 aproxima no rosto dele
            M = np.float32([[z, 0, cx_ * (1 - z) + ox], [0, z, cy_ * (1 - z) + oy]])
            im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        im = dblur(im, bl, bd)
        z = SHOTS[si][3]
        if prev and j < 2 and last is not None: w_ = (0.5, 0.2)[j]; im = im * (1 - w_) + last * w_
        if d and j == n - 1: last = im.copy()
        if si == 0: hook(im, j / FPS)
        enc.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes()); g += 1
    prev = d
enc.stdin.close(); enc.wait(); T = g / FPS

# áudio: fala do V1 limpa (passa-faixa + redução de ruído + compressor); depois o chiado real das churrasqueiras, mais baixo
def pcm(f, a, b, af):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-t", f"{b - max(0, a):.3f}", "-i", P(f"source/{f}.mov"), "-vn", "-af", af,
                          "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
N = int(T * SR); mix = np.zeros((N, 2), np.float32); rms = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
VOICE = "highpass=f=110,lowpass=f=7000,afftdn=nr=24:nf=-28:tn=1,agate=threshold=0.02:ratio=3:attack=5:release=180,acompressor=threshold=-20dB:ratio=3:makeup=4"
for si, ((f_, a, b, *_), t0) in enumerate(zip(SHOTS, T0)):
    pad = 0.12 if si else 0.0
    if si == 0:
        sr_, vv = wavfile.read(P("work/v1_voz_limpa.wav")); vv = vv.astype(np.float32) / 32768; x_ = np.stack([vv, vv], 1)
    else:
        sp = SPD.get(f_, 1.0)
        x_ = pcm(f_, a - pad, b + pad, "highpass=f=80" + (f",atempo={sp}" if sp != 1 else ""))
    x_ *= (0.16 if si == 0 else (0.022 if SPD.get(f_, 1.0) != 1 else 0.045)) / rms(x_)   # salão com conversa bem baixo
    fd = int(0.2 * SR); 
    if si: x_[:fd] *= np.linspace(0, 1, fd)[:, None]
    x_[-fd:] *= np.linspace(1, 0, fd)[:, None]
    i0 = int((t0 - (pad if a - pad >= 0 else 0)) * SR); m = min(len(x_), N - i0); mix[i0:i0 + m] += x_[:m]
_, wh = wavfile.read(P("assets/sfx/whooshfast.wav")); wh = wh.astype(np.float32) / 32768
if wh.ndim == 1: wh = np.stack([wh, wh], 1)
wh = wh / (np.abs(wh).max() + 1e-9) * 0.22; pk = int(np.argmax(np.abs(wh).sum(1)))
for t0 in T0[1:]:                                                  # whoosh com o pico na troca
    i0 = int(t0 * SR) - pk
    if i0 < 0: continue
    m = min(len(wh), N - i0); mix[i0:i0 + m] += wh[:m]
fo = int(0.4 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(P("work/audio.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", P("work/video.mp4"), "-i", P("work/audio.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
print(OUT, f"{T:.2f} s")

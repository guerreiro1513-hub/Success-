#!/usr/bin/env python3
"""Monta o vídeo a partir do timeline.json.

    python3 render.py                 # render final 1080x1920
    python3 render.py --preview       # render rápido 540x960 (validar ritmo)
    python3 render.py --do-zero       # ignora o cache de segmentos

Como trocar as falas pelos vídeos reais: ponha os arquivos em `falas/` com os
nomes `bloco1`, `bloco2`, `bloco3`, `bloco4` (.mov ou .mp4) e rode de novo.
Cada bloco que existir entra com a DURAÇÃO REAL do arquivo e o resto da linha
do tempo se reacomoda; os que não existirem viram cartela de placeholder com a
duração prevista. Legenda: se existir `falas/bloco1.srt`, ela é queimada.

Como trocar um B-roll: mude o campo `origem` do segmento no timeline.json.
"""
import argparse, hashlib, json, math, os, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
REAPROVEITAR = True
CACHE = os.path.join(RAIZ, "_cache")
SAIDA = os.path.join(RAIZ, "output")
GRAF = os.path.join(RAIZ, "graficos")
FONTES = "/mnt/skills/examples/canvas-design/canvas-fonts"
FALLBACK_FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ------------------------------------------------------------------ util
def ff(args, saida_erro=True):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y"] + args,
                       capture_output=True, text=True)
    if r.returncode and saida_erro:
        print("\nFALHA no ffmpeg:\n  " + " ".join(args) + "\n" + r.stderr[-2000:])
        sys.exit(1)
    return r


def duracao(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path], capture_output=True, text=True)
    for ln in r.stderr.splitlines():
        if "Duration:" in ln:
            h, m, s = ln.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def tem_audio(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path], capture_output=True, text=True)
    return "Audio:" in r.stderr


def fonte(nome, tam):
    from PIL import ImageFont
    for c in (os.path.join(FONTES, nome + ".ttf"), FALLBACK_FONTE):
        if os.path.exists(c):
            return ImageFont.truetype(c, tam)
    return ImageFont.load_default()


# ------------------------------------------------- enquadramento e giro
def cadeia_enquadre(W, H, rot, zoom, cx, cy, destino_w, destino_h):
    """Gira, recorta uma janela 9:16 e escala. O zoom sobe sozinho até o
    recorte caber dentro da imagem girada — nunca entra canto preto."""
    a = math.radians(abs(rot))
    if a > 1e-6:
        ca, sa = math.cos(a), math.sin(a)
        s = min(W / (W * ca + H * sa), H / (W * sa + H * ca))
        zoom = max(zoom, 1.0 / s * 1.005)
    else:
        s = 1.0
    uw, uh = W * s, H * s                      # área utilizável depois do giro
    cw = W / zoom
    ch = cw * destino_h / destino_w
    if ch > H / zoom:
        ch = H / zoom
        cw = ch * destino_w / destino_h
    cw, ch = int(cw // 2 * 2), int(ch // 2 * 2)
    # centro preso dentro da área utilizável
    lo_x, hi_x = (W - uw) / 2 + cw / 2, (W + uw) / 2 - cw / 2
    lo_y, hi_y = (H - uh) / 2 + ch / 2, (H + uh) / 2 - ch / 2
    px = min(max(cx * W, min(lo_x, hi_x)), max(lo_x, hi_x))
    py = min(max(cy * H, min(lo_y, hi_y)), max(lo_y, hi_y))
    x, y = int(px - cw / 2), int(py - ch / 2)

    f = []
    if a > 1e-6:
        r = f"{rot}*PI/180"
        f.append(f"rotate={r}:ow=rotw({r}):oh=roth({r}):c=black@0")
        # o giro expande a tela; reposiciona o recorte no centro expandido
        f.append(f"crop={cw}:{ch}:(iw-{cw})/2+{x - (W - cw) // 2}:(ih-{ch})/2+{y - (H - ch) // 2}")
    else:
        f.append(f"crop={cw}:{ch}:{x}:{y}")
    return f, zoom


# ------------------------------------------------------------ gráficos
PALETA = dict(fundo=(15, 17, 21), osso=(242, 244, 246), fraco=(150, 160, 170),
              acento=(92, 196, 180))


def card_placeholder(texto, caminho, w, h):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), PALETA["fundo"])
    d = ImageDraw.Draw(img)
    f1 = fonte("InstrumentSans-Bold", int(h * 0.030))
    f2 = fonte("InstrumentSans-Regular", int(h * 0.016))
    t = "  ".join(texto)
    bb = d.textbbox((0, 0), t, font=f1)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], h / 2 - (bb[3] - bb[1])), t,
           font=f1, fill=PALETA["osso"])
    d.line([(w / 2 - 70, h / 2 + 46), (w / 2 + 70, h / 2 + 46)], fill=PALETA["acento"], width=2)
    s = "substitua pondo o arquivo em falas/"
    bb = d.textbbox((0, 0), s, font=f2)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], h / 2 + 76), s, font=f2, fill=PALETA["fraco"])
    img.save(caminho)


def card_faltando(arquivo, caminho, w, h):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), (28, 16, 16))
    d = ImageDraw.Draw(img)
    f1 = fonte("InstrumentSans-Bold", int(h * 0.024))
    f2 = fonte("InstrumentSans-Regular", int(h * 0.015))
    for i, (t, f, cor) in enumerate([("B-ROLL FALTANDO", f1, (240, 200, 200)),
                                     (arquivo, f2, (190, 150, 150))]):
        bb = d.textbbox((0, 0), t, font=f)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], h / 2 - 40 + i * 60), t, font=f, fill=cor)
    img.save(caminho)


# ------------------------------------------------- sistema tipográfico
# Papéis (3, e só 3):
#   marcador  — número do capítulo, sans bold caixa alta, teal, tracking largo
#   pergunta  — Instrument Serif, o único papel grande; é a voz do vídeo
#   apoio     — sans regular, abaixo da pergunta, para nome/função e CTA
# Contraste entre papéis vem de tamanho + peso + cor + espaço, não só de tamanho.
# Texto claro sobre imagem: mais entrelinha, um pouco mais de tracking e sombra
# difusa, porque serif de haste fina some em fundo movimentado.
TIPO = dict(marcador=("InstrumentSans-Bold", 34, 8.0),
            pergunta=("InstrumentSerif-Regular", 116),
            apoio=("InstrumentSans-Bold", 31))
TEAL = (143, 211, 190)        # #8FD3BE — mint da placa da clínica
TEAL_CLARO = (196, 242, 231)      # linha de apoio: precisa vencer jaleco branco
OSSO = (255, 255, 255)


def _sombra(camada, raio=22, opacidade=150, desloc=(0, 7)):
    from PIL import Image, ImageFilter
    a = camada.split()[3].point(lambda p: int(p * opacidade / 255))
    s = Image.new("RGBA", camada.size, (0, 0, 0, 0))
    s.putalpha(a)
    s = s.filter(ImageFilter.GaussianBlur(raio))
    out = Image.new("RGBA", camada.size, (0, 0, 0, 0))
    out.alpha_composite(s, desloc)
    out.alpha_composite(camada)
    return out


def _tracked(d, x, y, txt, f, cor, tr):
    for c in txt:
        d.text((x, y), c, font=f, fill=cor)
        x += d.textlength(c, font=f) + tr


def _larg_tracked(d, txt, f, tr):
    return sum(d.textlength(c, font=f) + tr for c in txt) - tr


def _quebra(d, txt, f, max_larg):
    pal, linhas, atual = txt.split(), [], ""
    for p in pal:
        teste = (atual + " " + p).strip()
        if d.textlength(teste, font=f) > max_larg and atual:
            linhas.append(atual); atual = p
        else:
            atual = teste
    linhas.append(atual)
    return linhas


def png_texto(spec, base, w, h, seg):
    """Gera dois PNGs: o véu (fixo) e o texto (animado na entrada).

    Devolve (caminho_veu, caminho_texto, y_do_bloco).
    """
    from PIL import Image, ImageDraw, ImageFont, ImageChops
    def fo(nome, tam):
        for c in (os.path.join(FONTES, nome + ".ttf"), FALLBACK_FONTE):
            if os.path.exists(c):
                return ImageFont.truetype(c, tam)
        return ImageFont.load_default()

    esc = h / 1920.0
    max_larg = w - 2 * (seg["lateral"] + int(70 * esc))

    # --- véu: degradê curto no topo, só o bastante pra segurar a serifa
    veu = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veu)
    alt = int(960 * esc)
    for i in range(alt):
        vd.line([(0, i), (w, i)], fill=(8, 12, 16, int(195 * (1 - i / alt) ** 1.55)))
    cam_veu = base + "_veu.png"
    veu.save(cam_veu)

    # --- texto
    cam = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    estilo = spec.get("estilo", "pergunta")
    linhas = spec["linhas"]
    baixo = spec.get("posicao") == "baixo"
    y = seg["topo"] + int(70 * esc)

    if spec.get("marcador"):
        fm = fo(TIPO["marcador"][0], int(TIPO["marcador"][1] * esc))
        tr = TIPO["marcador"][2] * esc
        t = spec["marcador"]
        _tracked(d, (w - _larg_tracked(d, t, fm, tr)) / 2, y, t, fm, TEAL + (255,), tr)
        y += int(52 * esc)
        d.line([(w / 2 - 26 * esc, y + 4 * esc), (w / 2 + 26 * esc, y + 4 * esc)],
               fill=TEAL + (225,), width=max(1, int(2 * esc)))
        y += int(42 * esc)

    if estilo == "cta":
        # uma linha, sans 46px; "WhatsApp" na cor da marca
        fq = fo("InstrumentSans-Bold", int(46 * esc))
        ln = linhas[0]
        larg = d.textlength(ln, font=fq)
        x = (w - larg) / 2
        alvo = "WhatsApp"
        i = ln.find(alvo)
        partes = ([(ln[:i], OSSO), (alvo, TEAL), (ln[i + len(alvo):], OSSO)]
                  if i >= 0 else [(ln, OSSO)])
        for txt, cor in partes:
            if not txt:
                continue
            d.text((x, y), txt, font=fq, fill=cor + (255,))
            x += d.textlength(txt, font=fq)
        y += int(46 * 1.15 * esc)
    elif estilo == "pergunta":
        fq = fo(TIPO["pergunta"][0], int(TIPO["pergunta"][1] * esc))
        corpo = _quebra(d, linhas[0], fq, max_larg)
        for ln in corpo:
            bb = d.textbbox((0, 0), ln, font=fq)
            d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), ln, font=fq, fill=OSSO + (255,))
            y += int(TIPO["pergunta"][1] * 1.06 * esc)
        if len(linhas) > 1:
            fa = fo(TIPO["apoio"][0], int(TIPO["apoio"][1] * esc))
            tr = 4.0 * esc
            y += int(16 * esc)
            t = linhas[1].upper()
            _tracked(d, (w - _larg_tracked(d, t, fa, tr)) / 2, y, t, fa, TEAL_CLARO + (255,), tr)
    else:                                   # nome: serifa + função em caixa alta
        fq = fo(TIPO["pergunta"][0], int(TIPO["pergunta"][1] * esc))
        bb = d.textbbox((0, 0), linhas[0], font=fq)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), linhas[0], font=fq, fill=OSSO + (255,))
        y += int(TIPO["pergunta"][1] * 1.02 * esc)
        if len(linhas) > 1:
            fa = fo(TIPO["apoio"][0], int(TIPO["apoio"][1] * esc))
            tr = 4.5 * esc
            t = linhas[1].upper()
            _tracked(d, (w - _larg_tracked(d, t, fa, tr)) / 2, y, t, fa, TEAL_CLARO + (255,), tr)

    if spec.get("ancora_y"):
        pass
    if spec.get("seta"):
        cx, cy = w / 2, y + int(26 * esc)
        lado = int(12 * esc)
        d.polygon([(cx - lado, cy), (cx + lado, cy), (cx, cy + lado)], fill=TEAL + (255,))
        y += int(50 * esc)

    if spec.get("ancora_y"):                      # fundo do bloco nesta linha
        alvo = int(spec["ancora_y"] * esc)
        cam = ImageChops.offset(cam, 0, int(alvo - y))
    elif baixo:
        alt_bloco = y - (seg["topo"] + int(70 * esc))
        desloc = (h - seg["base"] - int(70 * esc)) - alt_bloco - (seg["topo"] + int(70 * esc))
        cam = ImageChops.offset(cam, 0, int(desloc))
    cam = _sombra(cam, int(22 * esc) or 1, 155, (0, int(7 * esc)))
    cam_txt = base + "_txt.png"
    cam.save(cam_txt)
    return cam_veu, cam_txt


# -------------------------------------------------------- um segmento
def chave_cache(spec, extras, saida):
    """Assinatura do segmento. Só re-renderiza o que mudou — é o que faz
    trocar uma fala custar segundos em vez de refazer o vídeo inteiro."""
    partes = [json.dumps(spec, sort_keys=True, ensure_ascii=False)] + [str(e) for e in extras]
    partes.append(str(int(os.stat(os.path.abspath(__file__)).st_mtime)))
    for f in extras:
        if isinstance(f, str) and os.path.exists(f):
            st = os.stat(f); partes.append(f"{st.st_size}:{int(st.st_mtime)}")
    h = hashlib.sha1("|".join(partes).encode()).hexdigest()
    cam = saida + ".chave"
    if os.path.exists(saida) and os.path.exists(cam) and open(cam).read() == h:
        return h, True
    return h, False


def grava_chave(saida, h):
    open(saida + ".chave", "w").write(h)


def render_broll(s, cfg, W, H, fps, idx, preview):
    src = os.path.join(RAIZ, s["origem"])
    saida = os.path.join(CACHE, f"seg{idx:02d}.mp4")
    h, ok = chave_cache(s, [src, W, H, fps, preview, cfg["look"]["comum"]], saida)
    if ok and REAPROVEITAR:
        return saida, s["dur_fonte"] / s.get("speed", 1.0)
    if not os.path.exists(src):
        print(f"  !! {s['id']} {s['rotulo']}: arquivo não encontrado — {s['origem']}")
        dur = s["dur_fonte"] / s.get("speed", 1.0)
        png = os.path.join(GRAF, f"faltando_{idx:02d}.png")
        card_faltando(s["origem"], png, W, H)
        ff(["-loop", "1", "-i", png, "-f", "lavfi", "-i",
            f"anullsrc=r=48000:cl=stereo", "-t", f"{dur:.3f}", "-r", str(fps),
            "-vf", f"scale={W}:{H},format=yuv420p", "-c:v", "libx264", "-crf", "20",
            "-preset", "veryfast", "-c:a", "aac", "-shortest", saida])
        return saida, dur

    # resolução real (o metadado de rotação já é aplicado na decodificação)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src], capture_output=True, text=True)
    sw = sh = None
    for ln in r.stderr.splitlines():
        if "Video:" in ln:
            for tk in ln.split(","):
                tk = tk.strip().split(" ")[0]
                if "x" in tk and tk.replace("x", "").isdigit():
                    sw, sh = map(int, tk.split("x")); break
    if "rotation of -90" in r.stderr or "rotation of 90" in r.stderr:
        if sw > sh:
            sw, sh = sh, sw

    vel = s.get("speed", 1.0)
    L = s["dur_fonte"]
    dur = L / vel
    enq = s.get("enquadre", {})
    cadeia, zoom_usado = cadeia_enquadre(
        sw, sh, s.get("rotacao", 0.0), enq.get("zoom", 1.0),
        enq.get("cx", 0.5), enq.get("cy", 0.5), W, H)

    vf = [s["wb"]] if s.get("wb") else []
    vf += cadeia

    punch = s.get("punch", 1.0)
    if punch > 1.001:
        n = max(2, int(round(dur * fps)))
        vf.append(f"scale={W*2}:{H*2}:flags=bicubic")
        vf.append(f"zoompan=z='1+{punch-1:.4f}*on/{n-1}':x='iw/2-(iw/zoom/2)':"
                  f"y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps}")
    else:
        vf.append(f"scale={W}:{H}:flags=bicubic")

    vf.append(cfg["look"]["comum"])
    if abs(vel - 1.0) > 1e-3:
        vf.append(f"setpts={1/vel:.6f}*PTS")
    vf += [f"fps={fps}", "format=yuv420p"]

    entradas = ["-ss", f"{s['in']:.3f}", "-t", f"{L:.3f}", "-i", src]
    fc_v = ",".join(vf)

    png = sobrepor_texto(s, idx, W, H, cfg)
    if png:
        ini, fim = janela_texto(s, dur)
        t_png = (fim - ini + 0.4) if s["texto"].get("estilo") == "nome" else dur
        for q in png:
            entradas += ["-loop", "1", "-framerate", str(fps), "-t", f"{t_png:.3f}", "-i", q]
        if s["texto"].get("estilo") == "nome":
            fc = filtro_nome(fc_v, 1, ini, fim, W, H)
        else:
            fc = filtro_texto(fc_v, 1, 2, ini, fim, H,
                              s["texto"].get("posicao") == "baixo")
        mapa = ["-filter_complex", fc, "-map", "[vo]"]
    else:
        mapa = ["-vf", fc_v, "-map", "0:v"]

    # ambiente do B-roll, baixo
    if tem_audio(src):
        af = f"atempo={max(0.5,min(2.0,vel)):.4f}," if abs(vel - 1.0) > 1e-3 else ""
        audio_args = ["-map", "0:a", "-af",
                      f"{af}highpass=f=80,volume={cfg['audio']['ambiente_db']}dB",
                      "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
    else:
        audio_args = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                      "-map", f"{2 if png else 1}:a", "-c:a", "aac", "-b:a", "160k"]

    crf = "28" if preview else "16"
    ff(entradas + mapa + audio_args + ["-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", crf,
       "-preset", "veryfast" if preview else "medium", saida])
    grava_chave(saida, h)
    return saida, dur


def png_veu_legenda(cam, w, h):
    """Degradê escuro muito suave no terço inferior. Nas referências a separação
    vem do cabelo escuro da pessoa; aqui o fundo é jaleco branco e sem isso o
    destaque em serifa branca desaparece. Fraco de propósito: não é caixa."""
    from PIL import Image, ImageDraw
    if os.path.exists(cam):
        return cam
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    alt = int(h * 0.42)
    for i in range(alt):
        d.line([(0, h - 1 - i), (w, h - 1 - i)],
               fill=(6, 10, 14, int(180 * (1 - i / alt) ** 1.15)))
    img.save(cam)
    return cam


def png_nome(spec, base, w, h, seg):
    """Lower-third no estilo da referência: filete mint, função em caixa alta
    com tracking largo, prenome leve e sobrenome em bold. Uma camada por linha,
    porque a revelação entra com atrasos diferentes."""
    from PIL import Image, ImageDraw, ImageFont
    def fo(nome, tam):
        for c in (os.path.join(FONTES, nome + ".ttf"), FALLBACK_FONTE):
            if os.path.exists(c):
                return ImageFont.truetype(c, tam)
        return ImageFont.load_default()

    esc = h / 1920.0
    x0 = int(80 * esc)
    prenome, sobrenome = spec["prenome"].upper(), spec["sobrenome"].upper()
    papel = spec.get("papel", "").upper()

    f_pre = fo("InstrumentSans-Regular", int(56 * esc))
    f_sob = fo("InstrumentSans-Bold", int(98 * esc))
    f_pap = fo("InstrumentSans-Regular", int(28 * esc))

    # empilhado de baixo pra cima: filete, função, prenome, sobrenome
    y_sob = int(962 * esc)        # bloco termina em y~1080, acima da legenda (y 1240)
    y_pre = y_sob - int(76 * esc)
    y_pap = y_pre - int(52 * esc)
    y_fil = y_pap - int(30 * esc)

    camadas = [(prenome,  f_pre, 11.0 * esc, (255, 255, 255, 210), y_pre, False),
               (sobrenome, f_sob,  2.5 * esc, (255, 255, 255, 255), y_sob, False),
               (papel,     f_pap,  7.5 * esc, TEAL + (255,),        y_pap, True)]

    # véu: o lower-third entra sobre jaleco branco, sem isso a mint desaparece
    veu = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veu)
    alt = int(900 * esc)
    for i in range(alt):
        vd.line([(0, h - 1 - i), (w, h - 1 - i)],
                fill=(8, 12, 16, int(225 * (1 - i / alt) ** 1.5)))
    cam_veu = f"{base}_veu.png"
    veu.save(cam_veu)
    caminhos = [cam_veu]
    for i, (txt, f, tr, cor, y, com_filete) in enumerate(camadas):
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        if txt:
            d = ImageDraw.Draw(img)
            if com_filete:
                d.line([(x0, y_fil), (x0 + int(64 * esc), y_fil)],
                       fill=TEAL + (255,), width=max(2, int(2 * esc)))
            x = x0
            for c in txt:
                d.text((x, y), c, font=f, fill=cor)
                x += d.textlength(c, font=f) + tr
            img = _sombra(img, int(20 * esc) or 1, 170, (0, int(5 * esc)))
        cam = f"{base}_n{i}.png"
        img.save(cam)
        caminhos.append(cam)
    return caminhos


def filtro_nome(fc_v, idx0, ini, fim, w, h, atrasos=(0.10, 0.0, 0.26)):
    """Revelação por máscara esquerda->direita, uma por linha, sobrenome na
    frente — é o que a referência faz. Cada camada entra como stream curto
    deslocado no tempo, pra o `geq` (caro) rodar só na janela visível."""
    REV, F = 0.50, 90.0 * w / 1080.0
    partes = [f"[0:v]{fc_v}[v0]"]
    # entrada idx0 = véu, sem máscara: só aparece e some
    partes.append(f"[{idx0}:v]format=rgba,setpts=PTS+{ini:.3f}/TB,"
                  f"fade=t=in:st={ini:.2f}:d=0.35:alpha=1,"
                  f"fade=t=out:st={max(ini, fim - 0.35):.2f}:d=0.35:alpha=1[veu]")
    partes.append(f"[v0][veu]overlay=0:0:format=yuv420:eof_action=pass[vv]")
    ent = "vv"
    idx0 += 1
    for k, atr in enumerate(atrasos):
        i0 = ini + atr
        prog = f"clip((T-{i0:.2f})/{REV},0,1)"
        alfa = (f"alpha(X,Y)*clip(((-{F:.0f})+{prog}*({w}+{F:.0f})-X)/{F:.0f},0,1)"
                f"*clip(({fim:.2f}-T)/0.35,0,1)")
        partes.append(f"[{idx0+k}:v]format=rgba,setpts=PTS+{ini:.3f}/TB,"
                      f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alfa}'[m{k}]")
        partes.append(f"[{ent}][m{k}]overlay=0:0:format=yuv420:eof_action=pass[v{k+1}]")
        ent = f"v{k+1}"
    partes[-1] = partes[-1].replace(f"[v{len(atrasos)}]", "[vo]")
    return ";".join(partes)


def filtro_texto(fc_v, i_veu, i_txt, ini, fim, h, baixo=False):
    """Véu parado + texto entrando com fade e uma subida curta.

    A subida é de 26px num quadro de 1920 e dura 0,5s com ease-out cúbico:
    o suficiente pra o olho registrar que o texto chegou, curto o suficiente
    pra não virar animação de template.
    """
    dy = (26 if not baixo else -26) * h / 1920.0
    fi, fo_ = 0.30, 0.30
    sai = max(ini + 0.4, fim - fo_)
    return (
        f"[0:v]{fc_v}[v];"
        f"[{i_veu}:v]format=rgba,fade=t=in:st={ini:.2f}:d={fi}:alpha=1,"
        f"fade=t=out:st={sai:.2f}:d={fo_}:alpha=1[ve];"
        f"[{i_txt}:v]format=rgba,fade=t=in:st={ini:.2f}:d={fi}:alpha=1,"
        f"fade=t=out:st={sai:.2f}:d={fo_}:alpha=1[tx];"
        f"[v][ve]overlay=0:0:format=yuv420:eof_action=pass[v1];"
        f"[v1][tx]overlay=0:"
        f"y='if(lt(t\,{ini + 0.5:.2f})\,{dy:.1f}*pow(1-max(0\,(t-{ini:.2f}))/0.5\,3)\,0)'"
        f":format=yuv420:eof_action=pass[vo]"
    )


def janela_texto(s, dur):
    t = s.get("texto")
    if not t:
        return 0.0, dur
    if "entra_do_fim" in t:
        ini = max(0.0, dur - t["entra_do_fim"])
    else:
        ini = t.get("entra", 0.3)
    fim = min(dur, ini + t["dura"]) if "dura" in t else dur
    return ini, fim


def sobrepor_texto(s, idx, W, H, cfg):
    if not s.get("texto"):
        return None
    base = os.path.join(GRAF, f"texto_{idx:02d}")
    if s["texto"].get("estilo") == "nome":
        return png_nome(s["texto"], base, W, H, cfg["seguranca_instagram"])
    return png_texto(s["texto"], base, W, H, cfg["seguranca_instagram"])


def loudnorm_2p(src, ini, dur, af_pre, alvo, tp=-1.5, lra=9):
    """loudnorm de duas passadas: a de uma passada erra o alvo em 1 a 2 LU,
    e com três blocos gravados em dias diferentes isso vira degrau audível."""
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}",
         "-i", src, "-af", f"{af_pre},loudnorm=I={alvo}:TP={tp}:LRA={lra}:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    try:
        bruto = r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1]
        m = json.loads(bruto)
        return (f"{af_pre},loudnorm=I={alvo}:TP={tp}:LRA={lra}"
                f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
                f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
                f":offset={m['target_offset']}:linear=true")
    except Exception:
        print("     (medição falhou, usando loudnorm de uma passada)")
        return f"{af_pre},loudnorm=I={alvo}:TP={tp}:LRA={lra}"


def acha_fala(bloco):
    for ext in (".mov", ".mp4", ".MOV", ".MP4", ".m4v"):
        p = os.path.join(RAIZ, "falas", f"bloco{bloco}{ext}")
        if os.path.exists(p):
            return p
    return None


def render_fala(s, cfg, W, H, fps, idx, preview):
    saida = os.path.join(CACHE, f"seg{idx:02d}.mp4")
    src = acha_fala(s["bloco"])
    a = cfg["audio"]
    srt0 = os.path.join(RAIZ, "falas", f"bloco{s['bloco']}.srt")
    h, ok = chave_cache(s, [src or "", srt0, W, H, fps, preview, cfg["look"]["comum"]], saida)
    if ok and REAPROVEITAR:
        return saida, duracao(saida), src is not None

    if src is None:
        dur = s["dur_prevista"]
        png = os.path.join(GRAF, f"placeholder_{s['bloco']}.png")
        card_placeholder([f"FALA {s['bloco']}", "·", "HUGO", "·", f"{dur:g}s"], png, W, H)
        entradas = ["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.3f}", "-i", png,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        vf = f"scale={W}:{H},format=yuv420p"
        png_t = sobrepor_texto(s, idx, W, H, cfg)
        if png_t:
            for q in png_t:
                entradas += ["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.3f}", "-i", q]
            ini, fim = janela_texto(s, dur)
            mapa = ["-filter_complex", filtro_texto(vf, 2, 3, ini, fim, H, s["texto"].get("posicao") == "baixo"), "-map", "[vo]"]
        else:
            mapa = ["-vf", vf, "-map", "0:v"]
        ff(entradas + mapa + ["-map", "1:a", "-t", f"{dur:.3f}", "-c:v", "libx264",
                              "-crf", "28" if preview else "18", "-preset", "veryfast",
                              "-c:a", "aac", "-b:a", "160k", "-ar", "48000", saida])
        grava_chave(saida, h)
        return saida, dur, False

    # ---- vídeo real da fala
    # Nada de aparar fala: as bordas saem da medição de energia do áudio
    # (ver falas/LEIA-ME.md). O corte só tira silêncio, nunca palavra.
    bruto = duracao(src)
    ini_src = s.get("in", 0.0)
    dur = min(s.get("dur_fonte", bruto - ini_src), bruto - ini_src)

    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src], capture_output=True, text=True)
    sw = sh = None
    for ln in r.stderr.splitlines():
        if "Video:" in ln:
            for tk in ln.split(","):
                tk = tk.strip().split(" ")[0]
                if "x" in tk and tk.replace("x", "").isdigit():
                    sw, sh = map(int, tk.split("x")); break
    if ("rotation of -90" in r.stderr or "rotation of 90" in r.stderr) and sw > sh:
        sw, sh = sh, sw

    def cadeia_fala():
        enq = s.get("enquadre", {})
        cad, _ = cadeia_enquadre(sw, sh, s.get("rotacao", 0.0), enq.get("zoom", 1.0),
                                 enq.get("cx", 0.5), enq.get("cy", 0.5), W, H)
        v = ([s["wb"]] if s.get("wb") else []) + cad
        v += [f"scale={W}:{H}:flags=bicubic", cfg["look"]["comum"], f"fps={fps}",
              "format=yuv420p"]
        return ",".join(v)

    crf = "28" if preview else "16"
    pre = "veryfast" if preview else "medium"

    # ---- cortes de B-roll POR CIMA da fala (o áudio não para)
    cortes = sorted(s.get("cortes", []), key=lambda c: c["em"])
    pedacos, t = [], 0.0
    for ci, c in enumerate(cortes):
        em, cd = c["em"], c["dur"]
        if em > t + 0.05:                       # trecho de fala antes do corte
            p = os.path.join(CACHE, f"parte{idx:02d}_f{ci}.mp4")
            ff(["-ss", f"{ini_src + t:.3f}", "-t", f"{em - t:.3f}", "-i", src,
                "-vf", cadeia_fala(), "-an", "-t", f"{em - t:.3f}",
                "-c:v", "libx264", "-crf", crf, "-preset", pre, p])
            pedacos.append(p)
        bsrc = os.path.join(RAIZ, c["origem"])
        rb = subprocess.run(["ffmpeg", "-hide_banner", "-i", bsrc], capture_output=True, text=True)
        bw = bh = None
        for ln in rb.stderr.splitlines():
            if "Video:" in ln:
                for tk in ln.split(","):
                    tk = tk.strip().split(" ")[0]
                    if "x" in tk and tk.replace("x", "").isdigit():
                        bw, bh = map(int, tk.split("x")); break
        if ("rotation of -90" in rb.stderr or "rotation of 90" in rb.stderr) and bw > bh:
            bw, bh = bh, bw
        enq = c.get("enquadre", {})
        cad, _ = cadeia_enquadre(bw, bh, c.get("rotacao", 0.0), enq.get("zoom", 1.0),
                                 enq.get("cx", 0.5), enq.get("cy", 0.5), W, H)
        vb = ([c["wb"]] if c.get("wb") else []) + cad
        pu = c.get("punch", 1.0)
        if pu > 1.001:
            nf = max(2, int(round(cd * fps)))
            vb += [f"fps={fps}", f"scale={W*2}:{H*2}:flags=bicubic",
                   f"zoompan=z='1+{pu-1:.4f}*on/{nf-1}':x='iw/2-(iw/zoom/2)':"
                   f"y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps}"]
        else:
            vb.append(f"scale={W}:{H}:flags=bicubic")
        vb += [cfg["look"]["comum"], f"fps={fps}", "format=yuv420p"]
        p = os.path.join(CACHE, f"parte{idx:02d}_c{ci}.mp4")
        ff(["-ss", f"{c['in']:.3f}", "-t", f"{cd:.3f}", "-i", bsrc,
            "-vf", ",".join(vb), "-an", "-t", f"{cd:.3f}",
            "-c:v", "libx264", "-crf", crf, "-preset", pre, p])
        pedacos.append(p)
        t = em + cd
    if dur > t + 0.05:                          # resto da fala depois do último corte
        p = os.path.join(CACHE, f"parte{idx:02d}_f{len(cortes)}.mp4")
        ff(["-ss", f"{ini_src + t:.3f}", "-t", f"{dur - t:.3f}", "-i", src,
            "-vf", cadeia_fala(), "-an", "-t", f"{dur - t:.3f}",
            "-c:v", "libx264", "-crf", crf, "-preset", pre, p])
        pedacos.append(p)

    if len(pedacos) == 1:
        mudo = pedacos[0]
    else:
        lst = os.path.join(CACHE, f"parte{idx:02d}_lista.txt")
        with open(lst, "w") as fh:
            for q in pedacos:
                fh.write(f"file '{q}'\n")
        mudo = os.path.join(CACHE, f"parte{idx:02d}_mudo.mp4")
        ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mudo])

    # ---- legenda e texto por cima do vídeo já montado
    # legenda: .ass tem cor por palavra-chave, o .srt não teria
    fc_v = "null"
    leg = os.path.join(RAIZ, "falas", f"bloco{s['bloco']}.ass")
    if not os.path.exists(leg):
        leg = os.path.join(RAIZ, "falas", f"bloco{s['bloco']}.srt")
    if os.path.exists(leg):
        fc_v = f"ass='{leg}':fontsdir='{FONTES}'"

    veu_leg = png_veu_legenda(os.path.join(GRAF, f"veu_legenda_{W}x{H}.png"), W, H)
    if fc_v == "null":
        fc_v = f"null"
    entradas = ["-i", mudo, "-loop", "1", "-framerate", str(fps),
                "-t", f"{dur:.3f}", "-i", veu_leg]
    png = sobrepor_texto(s, idx, W, H, cfg)
    if png:
        ini, fim = janela_texto(s, dur)
        t_png = (fim - ini + 0.4) if s["texto"].get("estilo") == "nome" else dur
        for q in png:
            entradas += ["-loop", "1", "-framerate", str(fps), "-t", f"{t_png:.3f}", "-i", q]
        if s["texto"].get("estilo") == "nome":
            fc = filtro_nome(fc_v, 1, ini, fim, W, H)
        else:
            fc = filtro_texto(fc_v, 1, 2, ini, fim, H,
                              s["texto"].get("posicao") == "baixo")
        mapa = ["-filter_complex", fc, "-map", "[vo]"]
    else:
        mapa = ["-filter_complex",
                f"[0:v]null[b];[1:v]format=rgba[vl];"
                f"[b][vl]overlay=0:0:format=yuv420:eof_action=pass[bv];"
                f"[bv]{fc_v}[vo]", "-map", "[vo]"]

    af = loudnorm_2p(src, ini_src, dur, "highpass=f=85,afftdn=nr=16:nf=-30",
                     a["fala_lufs"])
    ff(entradas + ["-ss", f"{ini_src:.3f}", "-t", f"{dur:.3f}", "-i", src] + mapa +
       ["-map", f"{(len(png) + 2) if png else 2}:a", "-af", af, "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-crf", crf, "-preset", pre,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", saida])
    grava_chave(saida, h)
    return saida, dur, True


# ------------------------------------------------------------- áudio
def trilha_duckada(total, chave_wav, cfg, saida):
    mus = os.path.join(RAIZ, cfg["audio"]["musica"])
    a = cfg["audio"]
    if not os.path.exists(mus):
        print("  trilha ausente — faixa de música fica silenciosa (musica/LEIA-ME.md)")
        ff(["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", f"{total:.3f}",
            "-c:a", "pcm_s16le", saida])
        return saida
    d = cfg["audio"]["ducking"]
    ff(["-stream_loop", "-1", "-i", mus, "-i", chave_wav, "-filter_complex",
        # nivela a trilha em vez de atenuar: o sintetizador entrega -43 LUFS na
        # abertura e -17 no fim, e a abertura caía abaixo do silencedetect
        f"[0:a]atrim=0:{total:.3f},asetpts=N/SR/TB,aresample=48000,"
        f"loudnorm=I=-25:TP=-6:LRA=4,afade=t=in:st=0:d=0.4,"
        f"afade=t=out:st={max(0,total-1.6):.2f}:d=1.6[m];"
        f"[1:a]aresample=48000[k];"
        f"[m][k]sidechaincompress=threshold={d['threshold']}:ratio={d['ratio']}:"
        f"attack={d['attack']}:release={d['release']}:makeup={d['makeup']}[o]",
        "-map", "[o]", "-t", f"{total:.3f}", "-c:a", "pcm_s16le", saida])
    return saida


# ------------------------------------------------------------- build
def build(preview, reaproveitar):
    global REAPROVEITAR
    REAPROVEITAR = reaproveitar
    cfg = json.load(open(os.path.join(RAIZ, "timeline.json")))
    fps = cfg["formato"]["fps"]
    W, H = (540, 960) if preview else (cfg["formato"]["w"], cfg["formato"]["h"])
    os.makedirs(CACHE, exist_ok=True); os.makedirs(SAIDA, exist_ok=True)
    os.makedirs(GRAF, exist_ok=True)

    print(f"\n{'='*66}\n  {cfg['projeto']}\n  {'PREVIEW ' + str(W) + 'x' + str(H) if preview else 'FINAL ' + str(W) + 'x' + str(H)}\n{'='*66}")
    partes, chaves, t = [], [], 0.0
    for i, s in enumerate(cfg["segmentos"]):
        if s["tipo"] == "broll":
            arq, dur = render_broll(s, cfg, W, H, fps, i, preview)
            real, marca = True, "B-ROLL  "
        else:
            arq, dur, real = render_fala(s, cfg, W, H, fps, i, preview)
            marca = "FALA    " if real else "cartela "
        partes.append(arq); chaves.append((dur, s["tipo"] == "fala" and real))
        rot = s.get("rotulo", f"bloco {s.get('bloco','')}")
        print(f"  {t:6.2f}s  {s['id']:3} {marca}{rot:24} {dur:5.2f}s"
              + ("" if s["tipo"] == "broll" or real else "  (placeholder)"))
        t += dur
    total = t
    print(f"  {'-'*58}\n  TOTAL {total:.2f}s")

    lista = os.path.join(CACHE, "lista.txt")
    with open(lista, "w") as fh:
        for p in partes:
            fh.write(f"file '{p}'\n")
    corpo = os.path.join(CACHE, "corpo.mp4")
    ff(["-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", corpo])

    # chave do ducking: só as falas reais tocam
    pedacos = []
    for i, (dur, e_fala) in enumerate(chaves):
        w = os.path.join(CACHE, f"chave{i:02d}.wav")
        if e_fala:
            ff(["-i", partes[i], "-vn", "-af", "aresample=48000", "-t", f"{dur:.3f}",
                "-c:a", "pcm_s16le", w])
        else:
            ff(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{dur:.3f}",
                "-c:a", "pcm_s16le", w])
        pedacos.append(w)
    lk = os.path.join(CACHE, "lista_chave.txt")
    with open(lk, "w") as fh:
        for p in pedacos:
            fh.write(f"file '{p}'\n")
    chave = os.path.join(CACHE, "chave.wav")
    ff(["-f", "concat", "-safe", "0", "-i", lk, "-c", "copy", chave])

    mus = trilha_duckada(total, chave, cfg, os.path.join(CACHE, "musica.wav"))

    nome = "hugo-almeida_PREVIEW.mp4" if preview else "hugo-almeida_FINAL.mp4"
    final = os.path.join(SAIDA, nome)
    vb = (["-crf", "28", "-preset", "veryfast"] if preview else
          ["-crf", "18", "-preset", "slow", "-maxrate", "16M", "-bufsize", "32M",
           "-profile:v", "high", "-level", "4.1"])
    mix = os.path.join(CACHE, "mix.wav")
    ff(["-i", corpo, "-i", mus, "-filter_complex",
        "[0:a][1:a]amix=inputs=2:normalize=0:dropout_transition=0[x]",
        "-map", "[x]", "-t", f"{total:.3f}", "-c:a", "pcm_s16le", mix])
    af_master = loudnorm_2p(mix, 0.0, total, "anull", cfg["audio"]["master_lufs"], tp=-1.3, lra=11)
    ff(["-i", corpo, "-i", mix, "-filter_complex",
        f"[1:a]{af_master},afade=t=out:st={max(0,total-0.8):.2f}:d=0.8[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264"] + vb +
       ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-t", f"{total:.3f}", final])
    tam = os.path.getsize(final) / 1e6
    print(f"\n  -> {os.path.relpath(final, RAIZ)}   {total:.2f}s · {tam:.1f} MB\n")
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="render rápido 540x960")
    ap.add_argument("--do-zero", action="store_true", help="limpa o cache antes")
    a = ap.parse_args()
    if a.do_zero and os.path.isdir(CACHE):
        shutil.rmtree(CACHE)
    build(a.preview, not a.do_zero)

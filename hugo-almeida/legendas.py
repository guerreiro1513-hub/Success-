#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Legendas em DOIS REGISTROS, decupado das referências do próprio cliente.

Na referência da Juliana (e na do Elisa Odonto) a legenda não é uma linha
uniforme: ela alterna entre

  CORRIDA  — itálico leve, pequeno, duas linhas no máximo, quieto
  DESTAQUE — a palavra-chave sozinha na tela, CAIXA ALTA, grande, tracking largo

É o destaque que dá ritmo ao vídeo, não o corte. Por isso as duas referências
seguram um plano só por 35s e 63s sem cansar.

Texto em falas/bloco{N}.txt. Sincronismo pela energia do áudio (não há modelo
de reconhecimento de fala neste ambiente): certo no nível de frase.

    python3 legendas.py
"""
import json, os, re, subprocess, sys
import numpy as np

RAIZ = os.path.dirname(os.path.abspath(__file__))
SR = 16000
VOG = "aeiouáéíóúâêôãõàü"

# as palavras que viram cartela de destaque (lista do master prompt)
DESTAQUES = ["Dr. Hugo Almeida", "25 anos", "adultos", "crianças", "consulta inicial",
             "escaneamento intraoral", "radiografias", "segunda consulta",
             "segurança", "WhatsApp", "abraço"]
MAX_CHARS = 26


def silabas(t):
    n = 0
    for p in re.findall(r"[A-Za-zÀ-ÿ0-9]+", t.lower()):
        if p == "25":
            n += 4; continue
        n += max(1, re.sub("[" + VOG + "]+", "V", p).count("V"))
    return n


def fatias_de_voz(path, ini, dur):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", path,
         "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90,lowpass=f=6000",
         "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768
    w = int(SR * 0.02); n = len(x) // w
    e = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1))
    edb = 20 * np.log10(np.maximum(e, 1e-7))
    piso, pico = np.percentile(edb, 12), np.percentile(edb, 96)
    voz = edb > piso + (pico - piso) * 0.22
    k = 9
    for i in range(n - k):
        if voz[i] and voz[i + k]:
            voz[i:i + k] = True
    fat, i = [], 0
    while i < n:
        if voz[i]:
            j = i
            while j < n and voz[j]:
                j += 1
            if (j - i) * 0.02 >= 0.12:
                fat.append((i * 0.02, j * 0.02))
            i = j
        else:
            i += 1
    return fat or [(0.0, dur)]


def blocos_de(texto):
    """Devolve [(texto, 'corrida'|'destaque')]. A palavra-chave sai sozinha."""
    restante = texto
    pedacos = []
    while restante:
        achado = None
        for k in sorted(DESTAQUES, key=len, reverse=True):
            m = re.search(re.escape(k), restante, re.IGNORECASE)
            if m and (achado is None or m.start() < achado[0]):
                achado = (m.start(), m.end(), m.group(0))
        if achado is None:
            pedacos.append((restante, "corrida")); break
        a, z, txt = achado
        if restante[:a].strip():
            pedacos.append((restante[:a], "corrida"))
        pedacos.append((txt, "destaque"))
        restante = restante[z:]

    saida = []
    for txt, tipo in pedacos:
        if tipo == "destaque":
            saida.append((txt.strip(), "destaque")); continue
        pal, atual = txt.split(), []
        for p in pal:
            atual.append(p)
            if (len(" ".join(atual)) >= MAX_CHARS or len(atual) >= 4
                    or re.search(r"[,.;:!?]$", p)) and len(atual) >= 2:
                saida.append((" ".join(atual), "corrida")); atual = []
        if atual:
            if saida and saida[-1][1] == "corrida" and len(atual) == 1:
                saida[-1] = (saida[-1][0] + " " + atual[0], "corrida")
            else:
                saida.append((" ".join(atual), "corrida"))
    return [(t.strip(" ,."), k) for t, k in saida if t.strip(" ,.")]


def tc(s):
    h = int(s // 3600); m = int((s % 3600) // 60)
    return f"{h:d}:{m:02d}:{s % 60:05.2f}"


def gera(bloco, src, ini, dur, texto, w=1080, h=1920):
    fat = fatias_de_voz(src, ini, dur)
    bl = blocos_de(" ".join(texto.split()))
    # o destaque pede mais tempo na tela do que o peso silábico dele daria
    pesos = [max(1, silabas(t)) * (2.1 if k == "destaque" else 1.0) for t, k in bl]
    total_voz = sum(b - a for a, b in fat)
    tot = sum(pesos)

    linhas, fi, na = [], 0, 0.0
    for (txt, kind), peso in zip(bl, pesos):
        quero, t0, resta = total_voz * peso / tot, None, total_voz * peso / tot
        while resta > 1e-6 and fi < len(fat):
            a, z = fat[fi]
            if t0 is None:
                t0 = a + na
            disp = (z - a) - na
            if disp > resta:
                na += resta; resta = 0
            else:
                resta -= disp; fi += 1; na = 0.0
        t1 = (fat[min(fi, len(fat) - 1)][0] + na) if fi < len(fat) else fat[-1][1]
        if t0 is None:
            t0 = fat[-1][1]
        linhas.append((max(0.0, t0), min(dur, max(t0 + 0.45, t1 + 0.06)), txt, kind))

    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Corrida,Work Sans,58,&H00FFFFFF,&H00101010,&H00000000,0,-1,0,0,100,100,0,0,1,0,5,2,150,150,505,1
Style: Destaque,Instrument Serif,120,&H00FFFFFF,&H00101010,&H00000000,0,-1,0,0,100,100,6,0,1,0,7,2,110,110,495,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = ""
    for a, z, t, kind in linhas:
        est = "Destaque" if kind == "destaque" else "Corrida"
        corpo = t.upper() if kind == "destaque" else t
        fade = "{\\fad(160,110)}" if kind == "destaque" else "{\\fad(110,80)}"
        ev += f"Dialogue: 0,{tc(a)},{tc(z)},{est},,0,0,0,,{fade}{corpo}\n"
    cam = os.path.join(RAIZ, "falas", f"bloco{bloco}.ass")
    open(cam, "w", encoding="utf-8").write(cab + ev)
    return linhas, total_voz, sum(silabas(t) for t, _ in bl)


if __name__ == "__main__":
    tl = json.load(open(os.path.join(RAIZ, "timeline.json")))
    for s in tl["segmentos"]:
        if s["tipo"] != "fala":
            continue
        b = s["bloco"]
        cam_txt = os.path.join(RAIZ, "falas", f"bloco{b}.txt")
        if not os.path.exists(cam_txt):
            print(f"  bloco{b}: falta falas/bloco{b}.txt"); continue
        texto = " ".join(open(cam_txt, encoding="utf-8").read().split())
        linhas, voz, syl = gera(b, os.path.join(RAIZ, "falas", f"bloco{b}.mov"),
                                s["in"], s["dur_fonte"], texto)
        nd = sum(1 for *_, k in linhas if k == "destaque")
        taxa = syl / max(voz, 0.01)
        aviso = "" if taxa <= 7.5 else f"  texto {taxa:.1f} síl/s — passa rápido"
        print(f"  bloco{b}: {len(linhas)} cartelas ({nd} de destaque) · {voz:.2f}s de voz{aviso}")

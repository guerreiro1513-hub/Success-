#!/usr/bin/env python3
"""v15: vídeo 1 -> "vem comigo" + porta -> vídeo 2 -> vídeo 3, falas contínuas e B-roll só por cima da voz.
Antes: ./juntar_falas.sh. Para trocar a ordem dos B-rolls, mexa em TRECHOS.

ATENÇÃO: as abas do notebook (03_ e 04_) mostram nome de paciente, os quadros (05_)
mostram marca de alinhador e o vídeo 2 tem um troféu com marcas. borrar.py e os
recortes abaixo existem para tirar isso da tela."""
import hashlib,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
C="_cache/v11"; os.makedirs(C,exist_ok=True); FPS=30
LOOK=json.load(open("timeline.json"))["look"]["comum"]
F="falas/inteiros/video%d.mov"; B="broll/"; M="../clinica-midori/02_CLINIC_FOOTAGE/"
WBF={1:"colorchannelmixer=rr=0.9656:gg=1.0013:bb=1.0890,eq=brightness=-0.0374",
     2:"colorchannelmixer=rr=1.0277:gg=0.9883:bb=1.0342,eq=brightness=-0.0084",
     3:"colorchannelmixer=rr=1.0506:gg=0.9852:bb=0.9973,eq=brightness=-0.0161"}
cc=lambda r,g,b,x="":f"colorchannelmixer=rr={r}:gg={g}:bb={b}"+x
LIMPO="_cache/limpo/"
def fala(v,a,n,z0=1,z1=1,cx=.5,cy=.4,src=None,k=None): return dict(k=k or f"hugo{v}_{a}",src=src or F%v,a=a/FPS,n=n,z0=z0,z1=z1,cx=cx,cy=cy,wb=WBF[v],vel=1)
def br(k,src,a,n,z0,z1,cx,cy,wb,vel=1,rot=0): return dict(k=k,src=src,a=a,n=n,z0=z0,z1=z1,cx=cx,cy=cy,wb=wb,vel=vel,rot=rot)
# n = quadros (30 por segundo). cx/cy = centro do recorte, 0..1
INICIO3=56   # o começo do vídeo 3 (Hugo no computador) virou B-roll de "escaneamento intraoral"
PORTA=570; VEM=16.87   # no vídeo 1: quadro em que a mão chega na porta / segundo em que diz "vem comigo"
TRECHOS=[
 # VÍDEO 1 (346)
 fala(1,0,78,1.0,1.02,.5,.33),
 fala(1,78,122,1.2,1.25,.5,0),                                                                # logo 3D acima da cabeça
 dict(br("fachada",B+"01_fachada.mov",.0,26,1.2,1.2,.583,.583,cc(1.0995,.9857,.8893),.72,-3),suave=1), # "ortodônticos de"
 dict(br("adulto",B+"05_quadros.mov",3.5,22,2.25,2.25,.53,.372,cc(.9826,1.0037,1.0164),.8),cx1=.445),  # "adultos": o recorte acompanha o quadro
 dict(br("crianca",B+"05_quadros.mov",1.65,54,2.2,2.2,.73,.395,cc(.9826,1.0037,1.0164),.5),cx1=.39),  # "crianças, desde os casos mais simples"
 br("consultorio2",M+"05_consultorio-02-bancada.mov",1.6,44,1.30,1.36,1.0,.45,cc(.99,.985,1.05,",eq=brightness=0.02:gamma=1.10")), # "aos mais complexos"
 # PORTA (52): só a cena da porta; o "vem comigo" entra como voz por cima
 fala(1,PORTA,52,1.0,1.10,.52,.30,k="porta"),
 # VÍDEO 2 (627)
 fala(2,0,57,1.0,1.02,.5,.42,LIMPO+"video2.mp4"),
 fala(2,57,139,1.12,1.16,.5,.44,LIMPO+"video2.mp4"),                                          # "você vai me contar..."
 fala(3,6,49,1.0,1.05,.6,.5,k="hugo_computador"),                                             # "escaneamento intraoral"
 br("scan3d",LIMPO+"scanner.mp4",.1,56,1.35,1.40,.37,.53,cc(.977,.9991,1.0865,",eq=brightness=0.03:gamma=1.10")),  # "algumas fotos"
 br("scan_perto",LIMPO+"scanner.mp4",.3,58,2.2,2.6,.34,.56,cc(.977,.9991,1.0865,",eq=brightness=0.03:gamma=1.10")),  # "exames complementares"
 br("modelos",B+"06_prateleira-premio.mov",.95,54,1.9,1.9,.80,.78,cc(.8805,1.0258,1.1803),.6),       # "como as radiografias": passeio pela fileira de modelos
 # "e será remarcada uma segunda consulta para esclarecermos todas as dúvidas": só ele falando, sem B-roll
 dict(fala(2,413,71,1.20,1.23,.5,.42,LIMPO+"video2b.mp4"),a=8/FPS),
 dict(fala(2,484,54,1.36,1.40,.49,.40,LIMPO+"video2b.mp4"),a=79/FPS),
 dict(br("alinhador",B+"04_tecnologia-alinhador.mov",.3,89,1.65,1.75,.46,.50,cc(.9419,1.0124,1.0651)),cx1=.40), # "e tipos de tratamentos...": fechado nas mãos
 # VÍDEO 3 (331): espaço da animação 3D
 fala(3,INICIO3,121,1.0,1.03,.5,.42),
 fala(3,177,210,1.15,1.19,.46,0),                                                             # frase e WhatsApp em 3D
]
FUNDO=br("recepcao",B+"02_recepcao.mov",3.2,25,1.03,1.14,.5,.5,cc(.944,1.0076,1.1125),1.3)   # só o fundo desfocado da cena final
TROCA=[200,594,811,936,1025]   # quadros em que o rosto dele sai ou volta: zoom rápido + sopro
SONS=[(f,"forte") for f in TROCA]+[(f,"leve") for f in (78,226,248,302,455,643,699,757,882)]+[(398,"porta"),(1146,"leve"),(1150,"batida"),(1190,"estalo"),(1350,"batida"),(1347,"forte")]
ESTALOS=[]   # preenchido por legenda(): instante de cada linha em destaque
QV={1:346,4:52,2:627,3:331}; INI={1:0,4:346,2:398,3:1025}   # 4 = "vem comigo" + porta
FALA=1356; FIM=1348; TOT=FIM+90; DUR=TOT/FPS   # a cena final entra em FIM, com fusão
def run(a): subprocess.run(["ffmpeg","-v","error","-y"]+a,check=True)
def trecho(i,t):
    h=hashlib.md5((json.dumps(t,sort_keys=True)+LOOK).encode()).hexdigest()[:8]
    o=f"{C}/{t['k']}_{h}.mp4"; n=t["n"]; f=[]
    if os.path.exists(o): return o
    tmp=o+".tmp.mp4"
    if t.get("suave"): f+=["scale=1620:2880",f"setpts=PTS/{t['vel']}","minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1"]
    elif t["vel"]!=1: f.append(f"setpts=PTS/{t['vel']}")
    f+=[f"fps={FPS}"]
    if t.get("rot"): f.append(f"rotate={t['rot']}*PI/180:ow=iw:oh=ih:bilinear=1,crop=iw*.91:ih*.91")
    f+=["scale=2160:3840:flags=lanczos"]
    z=f"({t['z0']}+({t['z1']}-{t['z0']})*on/{n})"
    f+=[f"zoompan=z='{z}':x='max(0,min(iw-iw/zoom,iw*({t['cx']}+({t.get('cx1',t['cx'])}-{t['cx']})*on/{n})-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{t['cy']}-ih/zoom/2))':d=1:s=1080x1920:fps={FPS}",
        t["wb"],LOOK,"setsar=1,format=yuv420p"]
    run(["-ss",f"{t['a']:.4f}","-i",t["src"],"-an","-vf",",".join(f),"-frames:v",str(n),"-c:v","libx264","-crf","13","-preset","fast",tmp])
    k=int(subprocess.run(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",tmp],capture_output=True,text=True).stdout)
    assert k==n,f"{o}: {k} quadros, esperava {n}"
    os.replace(tmp,o); return o
# ---------- legenda em blocos: "p" = linha pequena, "g" = linha grande. Cada palavra
# acende no instante em que é falada (palavras.json). Último campo = altura da base.
LEG={1:[[("p","Olá, sou o"),("g","Dr. Hugo Almeida")],[("p","ortodontista com mais de"),("g","25 anos")],[("p","de experiência")],[("p","em tratamentos"),("p","ortodônticos de"),1500],
 [("g","adultos e crianças"),470],[("p","desde os casos"),("g","mais simples"),520],[("p","aos"),("g","mais complexos")]],
2:[[("p","Na"),("g","consulta inicial")],[("p","você vai me contar"),("p","quais são todas as"),("g","suas queixas,")],[("p","faremos o"),("g","exame clínico"),("p","detalhado")],
 [("p","com"),("g","escaneamento"),("g","intraoral,")],[("p","tiraremos"),("g","algumas fotos")],[("p","e solicitaremos alguns"),("p","exames complementares")],
 [("p","como as"),("g","radiografias")],[("p","e será remarcada uma"),("g","segunda consulta")],[("p","para esclarecermos"),("g","todas as dúvidas")],[("p","e tipos de"),("g","tratamentos")],[("p","que podem ser realizados.")]],
4:[[("g","Vem comigo"),1560]],
3:[[("p","Quer fazer o seu"),("g","tratamento"),("g","ortodôntico")],[("p","comigo com"),("g","toda a segurança?")],[("p","Entre em contato com"),("p","o número do WhatsApp"),1600],[("p","que está aqui na legenda"),1600],
 [("p","que eu e minha equipe"),("p","estamos te aguardando"),("p","aqui no consultório."),1630],[("p","Um"),("G","abraço!")]]}
CONTA={"25":3}   # "vinte e cinco"
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"
def legenda():
    W=json.load(open("montagem/palavras.json")); ev=[]; ESTALOS.clear()
    for v in (1,4,2,3):
        p=W[str(v)]; i=0; o=(INI[v]-(INICIO3 if v==3 else 0))/FPS; fimv=min(INI[v]+QV[v],FIM+2)/FPS; b=[]
        for card in LEG[v]:
            y=next((l for l in card if isinstance(l,int)),1500 if v==3 else 1440); ls=[]
            for l in card:
                if isinstance(l,int): continue
                ws=[]
                for w in l[1].split():
                    ws.append((w,o+p[i][1],o+p[i+CONTA.get(w,1)-1][2])); i+=CONTA.get(w,1)
                ls.append((l[0],ws))
            b.append((y,ls))
        assert i==len(p),(v,i,len(p))
        for k,(y,ls) in enumerate(b):
            ESTALOS.extend(ws[0][1]+.03 for tam,ws in ls if tam in "gG")
            a=ls[0][1][0][1]; z=ls[-1][1][-1][2]; nx=b[k+1][1][0][1][0][1] if k+1<len(b) else fimv
            z=min(nx if nx-z<.6 or k+1==len(b) else z+.4,fimv)
            for camada in (0,1):
                t=""
                for n,(tam,ws) in enumerate(ls):
                    fonte=r"\\fnInstrument Serif\\fs150\\b0\\i1" .replace("150","215" if tam=="G" else "150") if tam in "gG" else r"\\fnInter SemiBold\\fs62\\b0\\i0"
                    fonte=fonte.replace("\\\\","\\")
                    cor=(r"\3c&HFFFFFF&\bord1.8" if tam in "gG" else r"\3c&H000000&\bord2") if camada else ""
                    t+=("\\N" if n else "")+"{"+fonte+cor+"}"
                    for m,(w,wa,_) in enumerate(ws):
                        q=int((wa-a)*1000); fim=("\\1a&H00&\\3a&H00&" if tam in "gG" else "\\1a&H00&\\3a&H50&") if camada else "\\1a&H50&\\3a&H50&"
                        t+=(" " if m else "")+"{\\1a&HFF&\\3a&HFF&\\t(%d,%d,%s)}%s"%(q,q+90,fim,w)
                fx="{\\an2\\pos(540,%d)\\fad(0,%d)%s}"%(y,60,"\\blur0.5" if camada else "\\blur20")
                ev.append(f"Dialogue: {camada},{ts(a)},{ts(z)},{'Texto' if camada else 'Sombra'},,0,0,0,,{fx}{t}")
    h="[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    h+="Style: Sombra,Inter,62,&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,14,0,2,60,60,470,1\nStyle: Texto,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,60,60,470,1"
    open(f"{C}/leg.ass","w").write(h+"\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
MUS={1:(33.5,10.356,.08),2:(21.53,9.509,.06),3:(12.3,10.9,1.0)}   # até onde toca, quanto volta, fusão
def trilha(m):
    """Emenda a música no próprio compasso até cobrir o vídeo (sem a vinheta do TikTok no fim)."""
    import numpy as np
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"musica/opcoes/musica{m}.wav","-ac","2","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
    fim,volta,fx=(int(x*48000) for x in MUS[m]); o=a[:fim].copy()
    while len(o)<DUR*48000:
        b=a[fim-volta-fx:fim]; r=np.linspace(0,np.pi/2,fx,dtype=np.float32)[:,None]
        o=np.vstack([o[:-fx],o[-fx:]*np.cos(r)+b[:fx]*np.sin(r),b[fx:]])
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","2","-i","-",f"{C}/trilha{m}.wav"],input=o.astype(np.float32).tobytes(),check=True)
BAIXA,ALTA=-14,2   # dB na trilha: enquanto fala / sem fala
def volume_por_fala():
    """Música baixa durante a fala e mais alta em toda pausa de 0,35 s ou mais (e na cena final)."""
    import numpy as np
    le=lambda f:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
    W=json.load(open("montagem/palavras.json")); P=sorted((INI[v]/FPS-(INICIO3/FPS if v==3 else 0)+a,INI[v]/FPS-(INICIO3/FPS if v==3 else 0)+b) for v in INI for _,a,b in W[str(v)])
    pausas=[]; z=0
    for a,b in P+[(DUR,DUR)]:
        if a-z>=.35: pausas.append((z,a))
        z=max(z,b)
    print("pausas com música alta:",[(round(a,2),round(b,2)) for a,b in pausas])
    v,x,m=(le(f"{C}/{k}.wav") for k in ("voz","efeitos","cama")); n=min(len(v),len(x),len(m)); v=v[:n]+x[:n]; t=np.arange(n)/48000; g=np.zeros(n)
    for a,b in pausas:   # sobe em 0,25 s e já está baixa quando a próxima palavra começa
        sobe=np.clip((t-a)/.25,0,1) if a>0 else np.ones(n); desce=np.clip((b-t)/.22,0,1) if b<DUR else 1
        g=np.maximum(g,np.minimum(sobe,desce)*(t>=a)*(t<=b))
    g=g*g*(3-2*g); ganho=10**((BAIXA+(ALTA-BAIXA)*g)/20)*np.clip(t/.15,0,1)*np.clip((DUR-t)/1.1,0,1)
    o=(v[:n]+m[:n]*ganho[:,None]).astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","2","-i","-","-c:a","pcm_f32le",f"{C}/pre.wav"],input=o.tobytes(),check=True)
def audio():
    for v in (1,2,3):
        d=QV[v]/FPS; ss=f'{(INICIO3 if v==3 else 0)/FPS:.4f}'
        # vídeo 3: antes da primeira palavra só há ruído de sala
        pre="volume='if(lt(t,0.60),0.15,1)':eval=frame," if v==3 else ""
        base=f"highpass=f=80,{pre}aresample=48000"
        r=subprocess.run(["ffmpeg","-hide_banner","-ss",ss,"-t",f"{d:.4f}","-i",F%v,"-vn","-af",base+",loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
        m=json.loads(r[r.rindex("{"):r.rindex("}")+1])
        if v==1: ganho1=-16-float(m["input_i"])   # o "vem comigo" usa o mesmo ganho do vídeo 1
        run(["-ss",ss,"-t",f"{d:.4f}","-i",F%v,"-vn","-af",base+f",loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={d-.04:.3f}:d=0.04,apad,atrim=0:{d:.5f}","-ac","2",f"{C}/voz{v}.wav"])
    d=QV[4]/FPS   # "vem comigo" por cima do som real da porta
    # a voz vira arquivo próprio antes da mistura: com as três entradas no mesmo grafo o atraso se perdia
    run(["-ss",str(VEM),"-t","0.74","-i",F%1,"-vn","-af",f"highpass=f=80,aresample=48000,volume={ganho1:.2f}dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.03,afade=t=out:st=0.68:d=0.06","-ac","2",f"{C}/vem.wav"])
    run(["-ss",str(PORTA/FPS),"-t",f"{d:.4f}","-i",F%1,"-vn","-af",f"highpass=f=120,aresample=48000,volume={ganho1-8:.2f}dB,afade=t=in:d=0.15,afade=t=out:st={d-.25:.3f}:d=0.25","-ac","2",f"{C}/som_porta.wav"])
    run(["-i",f"{C}/vem.wav","-i",f"{C}/som_porta.wav","-filter_complex",
      f"[0:a]adelay=4800S:all=1[x];"   # 100 ms: a palavra cai junto com a legenda
      f"[x][1:a]amix=2:normalize=0:duration=longest,apad,atrim=0:{d+.2:.5f}","-ac","2",f"{C}/voz4.wav"])
    L=list(INI); E=[x for v in L for x in ("-i",f"{C}/voz{v}.wav")]   # cada fala entra no quadro exato: emendar uma na outra acumulava atraso
    run(E+["-filter_complex","".join(f"[{k}]adelay={round(INI[v]*48000/FPS)}S:all=1[a{k}];" for k,v in enumerate(L))
      +"".join(f"[a{k}]" for k in range(len(L)))+f"amix={len(L)}:normalize=0:duration=longest,apad,atrim=0:{DUR:.4f}",f"{C}/voz.wav"])
    import efeitos; legenda(); tr=[f/FPS for f,_ in SONS]   # estalo só onde não há outro som a menos de 0,15 s
    efeitos.gera(f"{C}/efeitos.wav",DUR,[(f/FPS,k) for f,k in SONS]+[(t,"estalo") for t in ESTALOS if min(abs(t-x) for x in tr)>.15])
    for m in (2,"sem"):   # 2 = música escolhida; sem = só a voz, para usar a faixa pela biblioteca do Instagram
        if m!="sem":
            trilha(m)
            run(["-i",f"{C}/trilha{m}.wav","-af",f"atrim=0:{DUR:.4f},loudnorm=I=-24:TP=-4:LRA=7,aresample=48000",f"{C}/cama.wav"])
            volume_por_fala()
        else: run(["-i",f"{C}/voz.wav","-i",f"{C}/efeitos.wav","-filter_complex","amix=2:normalize=0","-c:a","pcm_f32le",f"{C}/pre.wav"])
        e=subprocess.run(["ffmpeg","-hide_banner","-i",f"{C}/pre.wav","-af","ebur128=framelog=quiet","-f","null","-"],capture_output=True,text=True).stderr
        g=-13.4-float(e.split("I:")[-1].split("LUFS")[0])
        run(["-i",f"{C}/pre.wav","-af",f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000",f"{C}/mix{m}.wav"])
if __name__=="__main__":
    import borrar
    os.makedirs(LIMPO,exist_ok=True)
    for x in ("scanner","video2","video2b"):
        if not os.path.exists(LIMPO+x+".mp4"): borrar.limpa(x,LIMPO+x+".mp4")
    assert sum(t["n"] for t in TRECHOS)==FALA
    
    with ThreadPoolExecutor(3) as ex: P=list(ex.map(lambda a:trecho(*a),enumerate(TRECHOS)))
    open(f"{C}/l.txt","w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in P))
    run(["-f","concat","-safe","0","-i",f"{C}/l.txt","-c","copy",f"{C}/mudo.mp4"])
    legenda(); audio()
    import compor; compor.faz(f"{C}/mudo.mp4",f"{C}/leg.ass",f"{C}/imagem.mp4",FIM,TOT,INI[2],TROCA,trecho(0,FUNDO))
    for m,nome in ((2,""),("sem","_sem-musica")):
        run(["-i",f"{C}/imagem.mp4","-i",f"{C}/mix{m}.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart",f"output/hugo-almeida_v15{nome}.mp4"])
    print("ok",DUR)

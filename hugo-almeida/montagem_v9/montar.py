#!/usr/bin/env python3
"""ATENÇÃO: as abas do notebook (03_ e 04_) mostram nome de paciente e os quadros (05_)
mostram marca de alinhador. O recorte desses três existe para tirar isso da tela.

v9: vídeo 1 -> vídeo 2 -> vídeo 3, falas contínuas e B-roll só por cima da voz.
Antes: ../juntar_falas.sh. Para trocar a ordem dos B-rolls, mexa em TRECHOS."""
import hashlib,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
C="_cache/v9"; os.makedirs(C,exist_ok=True); FPS=30
LOOK=json.load(open("timeline.json"))["look"]["comum"]
F="falas/inteiros/video%d.mov"; B="broll/"; M="../clinica-midori/02_CLINIC_FOOTAGE/"
WBF={1:"colorchannelmixer=rr=0.9656:gg=1.0013:bb=1.0890,eq=brightness=-0.0374",
     2:"colorchannelmixer=rr=1.0277:gg=0.9883:bb=1.0342,eq=brightness=-0.0084",
     3:"colorchannelmixer=rr=1.0506:gg=0.9852:bb=0.9973,eq=brightness=-0.0161"}
cc=lambda r,g,b,x="":f"colorchannelmixer=rr={r}:gg={g}:bb={b}"+x
def fala(v,a,n,z0=1,z1=1,cx=.5,cy=.4): return dict(k=f"hugo{v}",src=F%v,a=a/FPS,n=n,z0=z0,z1=z1,cx=cx,cy=cy,wb=WBF[v],vel=1)
def br(k,src,a,n,z0,z1,cx,cy,wb,vel=1,rot=0): return dict(k=k,src=src,a=a,n=n,z0=z0,z1=z1,cx=cx,cy=cy,wb=wb,vel=vel,rot=rot)
# n = quadros (30 por segundo). cx/cy = centro do recorte, 0..1
TRECHOS=[
 # VÍDEO 1 (346 quadros): Hugo até "ortodônticos de", B-roll de "adultos e crianças" até o fim
 fala(1,0,214,1.0,1.05,.5,.35),
 br("fachada",B+"01_fachada.mov",.25,44,1.08,1.08,.46,.5,cc(1.0995,.9857,.8893),1,-3),
 br("recepcao",B+"02_recepcao.mov",3.0,44,1.03,1.06,.5,.5,cc(.944,1.0076,1.1125)),
 br("logo",M+"01_recepcao-logo-midori.mov",4.2,44,1.0,1.04,.5,.45,cc(.90,1.0,1.28,",eq=brightness=0.05:gamma=1.18")),
 # VÍDEO 2 (627): Hugo até "clínico detalhado", B-roll de "escaneamento intraoral" até o fim
 fala(2,0,196,1.0,1.05,.5,.42),
 br("hugo_escaneamento",B+"04_tecnologia-alinhador.mov",1.5,50,1.2,1.2,.55,.52,cc(.9419,1.0124,1.0651)),
 br("scan3d",B+"03_tecnologia-scanner.mov",.8,55,2.7,2.7,.262,.7225,cc(.977,.9991,1.0865)),
 br("instrumentos",B+"07_instrumentos.mov",.6,58,1.45,1.52,.55,.62,cc(.9847,.9998,1.0504)),
 br("modelos",B+"06_prateleira-premio.mov",1.62,54,2.0,2.0,.68,.70,cc(.8805,1.0258,1.1803),.88),
 br("consultorio1",M+"04_consultorio-01-janela.mov",.4,73,1.0,1.04,.5,.5,cc(.99,.985,1.05,",eq=brightness=0.02:gamma=1.10")),
 br("consultorio2",M+"05_consultorio-02-bancada.mov",1.6,55,1.0,1.04,.5,.5,cc(.99,.985,1.05,",eq=brightness=0.02:gamma=1.10")),
 br("quadros",B+"05_quadros.mov",1.75,86,2.2,2.2,.5,.378,cc(.9826,1.0037,1.0164),.84),
 # VÍDEO 3 (400): Hugo na tela inteiro. Espaço da animação 3D.
 fala(3,0,400,1.0,1.06,.5,.42),
]
INI={1:0,2:346,3:973}; TOT=1373; DUR=TOT/FPS
def run(a): subprocess.run(["ffmpeg","-v","error","-y"]+a,check=True)
def trecho(i,t):
    h=hashlib.md5((json.dumps(t,sort_keys=True)+LOOK).encode()).hexdigest()[:8]
    o=f"{C}/{t['k']}_{h}.mp4"; n=t["n"]; f=[]
    if os.path.exists(o): return o
    tmp=o+".tmp.mp4"
    if t["vel"]!=1: f.append(f"setpts=PTS/{t['vel']}")
    f+=[f"fps={FPS}"]
    if t.get("rot"): f.append(f"rotate={t['rot']}*PI/180:ow=iw:oh=ih:bilinear=1,crop=iw*.91:ih*.91")
    f+=["scale=2160:3840:flags=lanczos"]
    z=f"({t['z0']}+({t['z1']}-{t['z0']})*on/{n})"
    f+=[f"zoompan=z='{z}':x='max(0,min(iw-iw/zoom,iw*{t['cx']}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{t['cy']}-ih/zoom/2))':d=1:s=1080x1920:fps={FPS}",
        t["wb"],LOOK,"setsar=1,format=yuv420p"]
    run(["-ss",f"{t['a']:.4f}","-i",t["src"],"-an","-vf",",".join(f),"-frames:v",str(n),"-c:v","libx264","-crf","13","-preset","fast",tmp])
    k=int(subprocess.run(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",tmp],capture_output=True,text=True).stdout)
    assert k==n,f"{o}: {k} quadros, esperava {n}"
    os.replace(tmp,o); return o
# ---------- legenda: * marca destaque; o tempo vem de palavras.json
LEG={1:["Olá, sou o","*Dr. Hugo Almeida","ortodontista","com mais de","*25 anos","de experiência","em tratamentos","ortodônticos de","*adultos e crianças","desde os casos","*mais simples","*aos mais complexos"],
2:["*Na consulta inicial","você vai me contar","quais são todas","as suas queixas,","faremos o","exame clínico detalhado","*com escaneamento intraoral,","tiraremos","algumas fotos","e solicitaremos","alguns exames","complementares como as","*radiografias","e será remarcada","*uma segunda consulta","para esclarecermos","*todas as dúvidas","e tipos de tratamentos","que podem ser","realizados."],
3:["Quer fazer o seu","tratamento ortodôntico","comigo com","*toda a segurança?","Entre em contato","com o número do","*WhatsApp","que está aqui","na legenda","que eu e minha equipe","estamos te","aguardando aqui","no consultório.","*Um abraço!"]}
CONTA={"25":3}   # "vinte e cinco"
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"
def legenda():
    W=json.load(open("montagem_v9/palavras.json")); ev=[]
    for v in (1,2,3):
        p=W[str(v)]; i=0; b=[]
        for x in LEG[v]:
            q=sum(CONTA.get(w,1) for w in x.lstrip("*").split()); b.append((x,p[i][1],p[i+q-1][2])); i+=q
        assert i==len(p),(v,i,len(p))
        fimv={1:346,2:627,3:400}[v]/FPS
        for j,(x,a,z) in enumerate(b):
            nx=b[j+1][1] if j+1<len(b) else fimv
            z=nx if nx-z<.45 else z+.25
            z=min(z,fimv)
            d=x[0]=="*"; x=x.lstrip("*"); o=INI[v]/FPS
            fx=r"{\fad(70,40)\t(0,110,\fscx100\fscy100)}" if d else r"{\fad(50,30)}"
            if d: fx=r"{\fscx92\fscy92\fad(70,40)\t(0,130,\fscx100\fscy100)}"
            s="Destaque" if d else "Corrida"
            ev.append(f"Dialogue: 0,{ts(o+a)},{ts(o+z)},{s}Halo,,0,0,0,,{fx}{{\\blur14}}{x}")
            ev.append(f"Dialogue: 1,{ts(o+a)},{ts(o+z)},{s},,0,0,0,,{fx}{{\\blur0.6}}{x}")
    st=lambda n,f,s,b,i,o,oc:f"Style: {n},{f},{s},&H00FFFFFF,&H00FFFFFF,{oc},&H00000000,{b},{i},0,0,100,100,0,0,1,{o},0,2,90,90,470,1"
    h="[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    h+="\n".join([st("CorridaHalo","Inter",72,-1,0,16,"&H50000000"),st("Corrida","Inter",72,-1,0,2.5,"&H60000000"),
                  st("DestaqueHalo","Instrument Serif",136,0,-1,20,"&H48000000"),st("Destaque","Instrument Serif",136,0,-1,2.5,"&H60000000")])
    open(f"{C}/leg.ass","w").write(h+"\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
def audio():
    q={1:346,2:627,3:400}
    for v in (1,2,3):
        d=q[v]/FPS
        # vídeo 3: antes da primeira palavra (2,75s) só há ruído de sala
        pre="volume='if(lt(t,2.45),0.12,1)':eval=frame," if v==3 else ""
        base=f"highpass=f=80,{pre}aresample=48000"
        r=subprocess.run(["ffmpeg","-hide_banner","-t",f"{d:.4f}","-i",F%v,"-vn","-af",base+",loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
        m=json.loads(r[r.rindex("{"):r.rindex("}")+1])
        run(["-t",f"{d:.4f}","-i",F%v,"-vn","-af",base+f",loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={d-.04:.3f}:d=0.04,apad,atrim=0:{d:.5f}","-ac","2",f"{C}/voz{v}.wav"])
    run(["-i",f"{C}/voz1.wav","-i",f"{C}/voz2.wav","-i",f"{C}/voz3.wav","-filter_complex","concat=n=3:v=0:a=1",f"{C}/voz.wav"])
    run(["-i",f"{C}/voz.wav","-i","musica/trilha.wav","-filter_complex",
      f"[0]asplit[v][k];[1]atrim=0:{DUR:.4f},aresample=48000,loudnorm=I=-26:TP=-6:LRA=4,aresample=48000,afade=t=in:d=0.3,afade=t=out:st={DUR-1.2:.3f}:d=1.2[m];"
      f"[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[d];[v][d]amix=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,atrim=0:{DUR:.4f}",f"{C}/mix.wav"])
if __name__=="__main__":
    assert sum(t["n"] for t in TRECHOS)==TOT
    
    with ThreadPoolExecutor(3) as ex: P=list(ex.map(lambda a:trecho(*a),enumerate(TRECHOS)))
    open(f"{C}/l.txt","w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in P))
    run(["-f","concat","-safe","0","-i",f"{C}/l.txt","-c","copy",f"{C}/mudo.mp4"])
    legenda(); audio()
    run(["-i",f"{C}/mudo.mp4","-i",f"{C}/mix.wav","-map","0:v","-map","1:a","-vf",f"ass={C}/leg.ass","-c:v","libx264","-crf","17","-preset","medium","-maxrate","16M","-bufsize","32M","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","output/hugo-almeida_v9.mp4"])
    print("ok",DUR)

"""Duas trilhas originais, no tamanho do vídeo. 100 bpm: 1 compasso = 2,4 s; a logo final (43,2 s) cai no tempo 72.
Instrumentos: FluidR3 GM (licença livre). Uso: python3 montagem/compor_musica.py"""
import mido,random,subprocess,os,tempfile
TB=480; BPM=100; SF="/usr/share/sounds/sf2/FluidR3_GM.sf2"; DUR=46.2
class Pista:
    def __init__(s,prog,canal,vol,pan=64,rev=60): s.p,s.c,s.v,s.pan,s.rev,s.n=prog,canal,vol,pan,rev,[]
    def t(s,b,nota,dur,vel,solto=.012):   # b = tempo (beat); pequenas variações de mão humana
        b=max(0,b+random.uniform(-solto,solto)); s.n.append((b,1,nota,max(1,min(127,int(vel+random.uniform(-4,4)))))); s.n.append((b+dur,0,nota,0))
    def faixa(s):
        m=mido.MidiTrack(); m.append(mido.Message("program_change",program=s.p,channel=s.c))
        for c,v in ((7,s.v),(10,s.pan),(91,s.rev),(93,8)): m.append(mido.Message("control_change",control=c,value=v,channel=s.c))
        a=0
        for b,on,n,v in sorted(s.n,key=lambda e:(round(e[0]*TB),e[1])):
            k=round(b*TB); m.append(mido.Message("note_on" if on else "note_off",note=n,velocity=v,channel=s.c,time=k-a)); a=k
        return m
def grava(pistas,nome,filtro):
    f=mido.MidiFile(ticks_per_beat=TB); c=mido.MidiTrack(); c.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(BPM))); f.tracks.append(c)
    f.tracks+= [p.faixa() for p in pistas]
    with tempfile.TemporaryDirectory() as d:
        f.save(d+"/a.mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r","48000","-o","synth.reverb.room-size=0.75","-o","synth.reverb.damp=0.35","-o","synth.reverb.level=0.55","-F",d+"/a.wav",SF,d+"/a.mid"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        subprocess.run(["ffmpeg","-v","error","-y","-i",d+"/a.wav","-af",filtro+f",apad,atrim=0:{DUR}","-ar","48000","-sample_fmt","s16",f"musica/{nome}.flac"],check=True)
# acordes: (baixo, notas do meio)
D=(38,[62,66,69,74]);AC=(37,[61,64,69,73]);Bm=(35,[62,66,71,74]);G=(43,[62,67,71,74]);As=(45,[62,64,69,76]);A=(45,[61,64,69,76]);Fm=(42,[61,66,69,73]);DF=(42,[62,66,69,74]);Em=(40,[62,67,71,76])
def piano():
    random.seed(7); pn=Pista(0,0,104,60,70); ce=Pista(42,1,62,76,75); co=Pista(48,2,58,50,85); ag=Pista(48,3,50,84,90); br=Pista(8,4,58,90,95)
    seq=[D,AC,Bm,G,As,D,AC,Bm,Fm,G,DF,Em,A,Bm,G,D,AC,G]
    forca=[66,66,66,66,64]+[62]*8+[58,60,66,68,70]
    for i,(b,n) in enumerate(seq):
        t=i*4; v=forca[i]
        pn.t(t,b,3.9,v-4); pn.t(t+2,b+12,1.9,v-12)
        for k,x in enumerate([0,2,1,3,2,1,3,2]):
            if i in(0,13) and k%2: continue            # abertura e pausa da "segurança": respira
            pn.t(t+k*.5,n[x],.9,v-6+(5 if k%4==0 else 0))
        if 5<=i: ce.t(t,b+(12 if b<40 else 0),4.05,46 if i<13 else 52,0)
        if 5<=i:
            for x in n[:3]: co.t(t,x-12 if x>66 else x,4.1,40 if i<13 else 48,0)
        if i>=15: ag.t(t,n[3]+12 if n[3]<74 else n[3],4.1,46,0)
    # melodia curta, só nas respirações
    for b,x,d in ((2,81,2),(10,78,1.5),(15,79,1),(16,76,3),(34,81,1.5),(36,78,3),(50,79,1),(51,78,1),(52,74,2),(60,78,1.5),(61.5,81,2.5),(64,85,2),(66,81,2),(68,79,1.5),(69.5,81,.5),(70,83,1),(71,85,1)): pn.t(b,x,d,60 if b<60 else 70)
    for x in (26,38,45,50,57,62,66,69): pn.t(72,x,5,52,.02)
    for x in (50,57,62,66): co.t(72,x,4.4,38,0)
    ce.t(72,38,4.4,42,0); ag.t(72,81,4.4,40,0)
    for k,x in enumerate((74,78,81,86,90)): br.t(72+k*.25,x,2,56)
    grava([pn,ce,co,ag,br],"trilha_piano","highpass=f=35,equalizer=f=1800:t=q:w=0.9:g=-3,equalizer=f=250:t=q:w=1:g=-1.5,treble=g=4:f=5000")
def moderna():
    random.seed(11); ep=Pista(4,0,76,58,45); bx=Pista(33,1,124,64,10); mt=Pista(12,2,86,84,55); pad=Pista(89,3,46,50,70); gt=Pista(28,4,66,40,35); bt=Pista(0,9,122,64,28); br=Pista(8,5,56,90,90)
    F=(29,[57,60,64,67]);Gs=(31,[59,62,64,69]);Am=(33,[55,60,64,67]);Ce=(28,[55,59,62,67]);Dm=(26,[57,60,65,69]);C=(24,[55,59,64,67])
    seq=[F,Gs,Am,Ce,F,F,Gs,Am,Ce,F,Gs,Dm,Gs,Am,Gs,F,Gs,Am]
    for i,(b,n) in enumerate(seq):
        t=i*4; pausa=i==13
        for q,d,v in ((0,1.4,60),(1.5,.9,52),(3,.9,50)) if not pausa else ((0,3.8,54),):
            for x in n: ep.t(t+q,x,d,v+(4 if i>=15 else 0))
        if i>=1 and not pausa:
            bx.t(t,b+12,1.3,74,.005); bx.t(t+1.5,b+12,.45,62,.005); bx.t(t+2.5,b+12,.9,68,.005)
            if i>=5: bx.t(t+3.5,b+19,.4,58,.005)
        if i>=5:
            for x in n[:3]: pad.t(t,x,4.05,44,0)
        if i>=5 and not pausa:                          # marimba: desenho fixo, é o que fica na cabeça
            for q,x in ((.5,3),(1,2),(2,3),(2.75,1),(3.5,2)): mt.t(t+q,n[x]+12,.4,58)
        if i>=9 and not pausa:
            for q in (.75,1.75,2.25,3.25): gt.t(t+q,n[int(q)%4]+12,.2,46)
        if i>=1 and not pausa:
            bt.t(t,36,.3,78,.004); bt.t(t+2.5,36,.3,66,.004)
            for k in range(8): bt.t(t+k*.5,82,.2,34+(10 if k%2 else 0),.008)
            if i>=3:
                for q in (1,3): bt.t(t+q,37 if i<5 else 39,.2,50,.006)
        if i in(4,12,14): 
            for k,q in enumerate((3,3.5,3.75)): bt.t(t+q,42,.1,40+6*k)
    for x in (41,48,57,60,64,67,72): ep.t(72,x,4,64,.01)
    bx.t(72,41,3.5,74,0); bt.t(72,36,.3,80,0); bt.t(72,49,3,38,0)
    for x in (57,60,64): pad.t(72,x,4,44,0)
    for k,x in enumerate((76,79,84,88)): br.t(72+k*.25,x,2,54)
    grava([ep,bx,mt,pad,gt,bt,br],"trilha_moderna","highpass=f=35,equalizer=f=1800:t=q:w=0.9:g=-3,equalizer=f=300:t=q:w=1:g=-5,bass=g=3:f=100,treble=g=7:f=4500,acompressor=threshold=0.2:ratio=2:attack=15:release=150")
if __name__=="__main__": piano(); moderna(); print("ok")

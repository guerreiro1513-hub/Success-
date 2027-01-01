"""Alinhamento forçado com modelo acústico local (fones do inglês aproximando o português)."""
import subprocess,re,sys,os,tempfile
from pocketsphinx import Decoder, get_model_path
R="/home/user/Success-/hugo-almeida/falas/inteiros/"
D={}
def w(p,f): D[p]=f
for l in '''olá OW L AA
sou S OW
o UW
doutor D OW T OW R
hugo UW G UW
almeida AO M EY D AH
ortodontista AO R T OW D OW N CH IY S T AH
com K OW N
mais M AY S
de JH IY
vinte V IY N CH IY
e IY
cinco S IY N K UW
anos AA N UW S
experiência IH S P EH R IY EY N S IY AH
em EY N
tratamentos T R AA T AH M EY N T UW S
tratamento T R AA T AH M EY N T UW
ortodônticos AO R T OW D OW N CH IY K UW S
ortodôntico AO R T OW D OW N CH IY K UW
adultos AH D UW T UW S
crianças K R IY AE N S AH S
desde D EY Z JH IY
os UW S
casos K AA Z UW S
simples S IY N P L IY S
aos AW S
complexos K OW N P L EH K S UW S
na N AH
consulta K OW N S UW T AH
inicial IY N IY S IY AW
você V OW S EY
vai V AY
me M IY
contar K OW N T AA R
quais K W AY S
qual K W AW
são S AW N
todas T OW D AH S
as AH S
suas S UW AH S
queixas K EY SH AH S
faremos F AH R EY M UW S
exame IH Z AE M IY
detalhamento D EH T AH L Y AH M EY N T UW
clínico K L IY N IY K UW
detalhado D EH T AH L Y AA D UW
escaneamento IH S K AH N IY AH M EY N T UW
intraoral IY N T R AH OW R AW
tiraremos CH IY R AH R EY M UW S
algumas AW G UW M AH S
fotos F AO T UW S
solicitaremos S OW L IY S IY T AH R EY M UW S
alguns AW G UW N S
exames IH Z AE M IY S
complementares K OW N P L EH M EY N T AA R IY S
como K OW M UW
a AH
radiografias HH AA JH IY OW G R AH F IY AH S
radiografia HH AA JH IY OW G R AH F IY AH
será S EH R AA
remarcada HH EH M AH K AA D AH
agendado AH ZH EY N D AA D UW
agendada AH ZH EY N D AA D AH
uma UW M AH
segunda S IY G UW N D AH
para P R AH
esclarecermos IH S K L AH R EH S EY R M UW S
dúvidas D UW V IY D AH S
tipos CH IY P UW S
que K IY
podem P AO D EY N
ser S EY
realizados HH EH AH L IY Z AA D UW S
quer K EH
pra P R AH
fazer F AH Z EY
seu S EW
comigo K OW M IY G UW
toda T OW D AH
segurança S EH G UW R AE N S AH
entre EY N T R IY
contato K OW N T AA T UW
número N UW M EH R UW
do D UW
whatsapp W AA T Z AE P IY
está IH S T AA
tá T AA
aqui AH K IY
legenda L EH ZH EY N D AH
eu EW
minha M IY N Y AH
equipe EH K IY P IY
estamos IH S T AE M UW S
estaremos IH S T AH R EY M UW S
te CH IY
aguardando AH G W AH D AE N D UW
no N UW
consultório K OW N S UW T AO R IY UW
um UW N
abraço AH B R AA S UW'''.replace("EW","EH UW").splitlines():
    a,*b=l.split(); D[a]=" ".join(b)
dic=tempfile.mktemp(".dict"); open(dic,"w").write("".join(f"{k} {v}\n" for k,v in D.items()))
def audio(v,a,z):
    return subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(z-a),"-i",("/home/user/Success-/hugo-almeida/falas/video1.mp4" if v==1 else R+f"video{v}.mov"),"-vn","-ac","1","-ar","16000","-af","highpass=f=80,volume=22dB,alimiter=limit=0.9","-f","s16le","-"],capture_output=True).stdout
def alinha(v,a,z,txt):
    d=Decoder(hmm=get_model_path("en-us/en-us"),lm=None,dict=dic,beam=1e-100,wbeam=1e-80,pbeam=1e-100,loglevel="ERROR",samprate=16000)
    d.set_align_text(txt.lower())
    d.start_utt(); d.process_raw(audio(v,a,z),full_utt=True); d.end_utt()
    segs=[(s.word,a+s.start_frame/100,a+(s.end_frame+1)/100) for s in d.seg() if s.word not in("<s>","</s>","<sil>","NULL","(NULL)")]
    return d.hyp().score if d.hyp() else None, segs
if __name__=="__main__":
    def testa(n,v,a,z,ops):
        print("\n#",n)
        for t in ops:
            try: sc,s=alinha(v,a,z,t)
            except Exception as e: sc,s=None,[]; print("   ERRO",repr(e)[:200])
            print("  score",sc,"|"," ".join(f"{w}@{x:.2f}" for w,x,y in s) or "FALHOU: "+t)
    testa("V1",1,.6,11.55,["olá sou o doutor hugo almeida ortodontista com mais de vinte e cinco anos de experiência em tratamentos ortodônticos de adultos crianças desde os casos mais simples aos mais complexos",
      "olá sou o doutor hugo almeida ortodontista com vinte e cinco anos de experiência em tratamentos ortodônticos de adultos crianças desde os casos mais simples aos mais complexos",
      "olá sou o doutor hugo almeida ortodontista com mais de vinte e cinco anos de experiência em tratamentos ortodônticos de adultos e crianças desde os casos mais simples aos mais complexos",
      "olá sou o doutor hugo almeida ortodontista com vinte e cinco anos de experiência de tratamentos ortodônticos de adultos e crianças desde os casos mais simples aos mais complexos"])
    testa("V2a",2,.3,4.7,["na consulta inicial você vai me contar quais são todas as suas queixas","na consulta inicial você vai me contar quais são todas suas queixas","na consulta inicial você vai me contar qual são todas suas queixas"])
    testa("V2b",2,4.6,8.2,["faremos o exame clínico detalhado com escaneamento intraoral","faremos o detalhamento clínico com o escaneamento intraoral","faremos o exame clínico detalhado com o escaneamento intraoral"])
    testa("V2c",2,8.1,13.7,["tiraremos algumas fotos e solicitaremos alguns exames complementares como as radiografias","tiraremos algumas fotos e solicitaremos alguns exames complementares como a radiografia"])
    testa("V2d",2,13.6,20.7,["e será remarcada uma segunda consulta para esclarecermos todas as dúvidas e tipos de tratamentos que podem ser realizados","e será agendado uma segunda consulta para esclarecermos todas as dúvidas e tipos de tratamentos que podem ser realizados","e será agendada uma segunda consulta para esclarecermos todas as dúvidas e tipos de tratamentos que podem ser realizados"])
    testa("V3a",3,2.6,5.9,["quer fazer o seu tratamento ortodôntico comigo com toda a segurança","pra fazer seu tratamento ortodôntico comigo com toda a segurança","quer fazer seu tratamento ortodôntico comigo com toda a segurança"])
    testa("V3b",3,5.8,9.05,["entre em contato com o número do whatsapp que está aqui na legenda","entre em contato com o número de whatsapp que está na legenda","entre em contato com o número do whatsapp que está na legenda"])
    testa("V3c",3,9.0,13.3,["que eu e minha equipe estamos te aguardando aqui no consultório um abraço","e eu e minha equipe estaremos te aguardando um abraço","que eu e minha equipe estaremos te aguardando aqui no consultório um abraço","e eu e minha equipe estaremos te aguardando aqui no consultório um abraço"])

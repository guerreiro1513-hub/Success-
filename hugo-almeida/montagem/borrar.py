"""Borra regiões que acompanham o movimento da câmera (nome de paciente, marcas).
Caixas em pixels do original 2160x3840, medidas no quadro `ref`."""
import subprocess,sys,os,numpy as np,cv2
W,H=2160,3840
ALVOS={
 "video2":dict(src="falas/inteiros/video2.mov",a=0,n=200,ref=30,busca=70,modelo=(1000,520,300,420),caixas=[(1018,540,250,390,26)]),
 "video2b":dict(src="falas/inteiros/video2.mov",a=13.5,n=136,ref=45,busca=70,modelo=(1094,724,300,420),caixas=[(1112,744,250,390,26)]),
 "scanner":dict(src="broll/03_tecnologia-scanner.mov",a=.6,n=70,ref=12,busca=90,modelo=(420,2080,480,330),
                caixas=[(1130,2185,80,140,26)],
                # faixa das abas e do endereço: borrada só dentro do contorno, sem vazar na moldura
                faixa=([(156,1968),(976,1982),(990,2040),(170,2030)],24)),
}
def le(src,a,n,vf,pix,w,h,c):
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a),"-i",src,"-an","-vf","fps=30,"+vf,"-frames:v",str(n),"-pix_fmt",pix,"-f","rawvideo","-"],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(w*h*c)
        if len(b)<w*h*c: break
        yield np.frombuffer(b,np.uint8).reshape(h,w,c).copy()
    p.wait()
def limpa(nome,saida):
    A=ALVOS[nome]
    g=[f[:,:,0] for f in le(A["src"],A["a"],A["n"],f"scale={W//2}:{H//2}","gray",W//2,H//2,1)]
    mx,my,mw,mh=[v//2 for v in A["modelo"]]; T=g[A["ref"]][my:my+mh,mx:mx+mw]; pos={A["ref"]:(mx,my)}; piso=1
    for ordem in (range(A["ref"]+1,len(g)),range(A["ref"]-1,-1,-1)):
        x,y=mx,my
        for i in ordem:
            b=A["busca"]//2; x0,y0=max(0,x-b),max(0,y-b)
            j=g[i][y0:y+mh+b,x0:x+mw+b]; r=cv2.matchTemplate(j,T,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r)
            x,y=x0+p[0],y0+p[1]; pos[i]=(x,y); piso=min(piso,v)
    print(nome,len(g),"quadros; pior encaixe %.3f"%piso,"desloc max",max(abs(p[0]-mx)+abs(p[1]-my) for p in pos.values())*2,"px")
    assert piso>.6,"rastreio perdeu o alvo"
    w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-c:v","libx264","-crf","10","-preset","veryfast",saida],stdin=subprocess.PIPE)
    for i,f in enumerate(le(A["src"],A["a"],A["n"],f"scale={W}:{H}","bgr24",W,H,3)):
        dx,dy=(pos[i][0]-mx)*2,(pos[i][1]-my)*2
        for (x,y,cw,ch,s) in A["caixas"]:
            m=3*s//2+10; X0,Y0=max(0,x+dx-m),max(0,y+dy-m); X1,Y1=min(W,x+dx+cw+m),min(H,y+dy+ch+m)
            R=f[Y0:Y1,X0:X1]; M=np.zeros(R.shape[:2],np.float32)
            M[max(0,y+dy-Y0):y+dy+ch-Y0,max(0,x+dx-X0):x+dx+cw-X0]=1
            M=cv2.GaussianBlur(cv2.dilate(M,np.ones((9,9))),(0,0),5)[...,None]
            B=cv2.GaussianBlur(R,(0,0),s); f[Y0:Y1,X0:X1]=(R*(1-M)+B*M).astype(np.uint8)
        if "faixa" in A:
            P,s=A["faixa"]; P=np.array([(x+dx,y+dy) for x,y in P]); X0,Y0=P.min(0)-90; X1,Y1=P.max(0)+90
            X0,Y0=max(0,X0),max(0,Y0); R=f[Y0:Y1,X0:X1].astype(np.float32); M=np.zeros(R.shape[:2],np.float32)
            cv2.fillPoly(M,[(P-[X0,Y0]).astype(np.int32)],1.0)
            B=cv2.GaussianBlur(R*M[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(M,(0,0),s),1e-3)[...,None]
            m=cv2.GaussianBlur(M,(0,0),1.5)[...,None]; f[Y0:Y1,X0:X1]=np.clip(R*(1-m)+B*m,0,255).astype(np.uint8)
        w.stdin.write(f.tobytes())
    w.stdin.close(); assert w.wait()==0
if __name__=="__main__": limpa(sys.argv[1],sys.argv[2])

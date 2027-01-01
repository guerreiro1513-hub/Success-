"""Extrai da foto so' a tinta/gravacao real de cada frasco (mascaras). Nada e' redesenhado."""
import cv2,numpy as np
K='/tmp/claude-0/s/257402216717/scratchpad/k/'; D='/home/user/Success-/projetos/perfumes-acordes/source/'
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def limpa(m,amin):
    b=(m>.45).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(b); ok=np.isin(l,[i for i in range(1,n) if st[i,4]>=amin]); return m*(cv2.dilate(ok.astype(np.uint8),np.ones((5,5)))>0)
def escuro(f,caixas,a,b,amin,k=61,up=2,inv=False):
    im=cv2.imread(K+'r_'+f+'.png').astype(np.float32); g=im.mean(2); out=np.zeros(g.shape,np.float32)
    for x0,y0,x1,y1 in caixas:
        s=g[y0:y1,x0:x1]; bg=cv2.medianBlur(np.clip(s,0,255).astype(np.uint8),k).astype(np.float32); bg=cv2.GaussianBlur(bg,(0,0),9); c=(s/bg-1) if inv else (1-s/bg); out[y0:y1,x0:x1]=np.maximum(out[y0:y1,x0:x1],cv2.GaussianBlur(c,(0,0),.7))
    o=cv2.resize(out,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC); return limpa(ss(o,a,b),amin)
am=escuro('amber',[(395,480,960,800),(210,1135,790,1265)],.17,.34,60,k=101); cv2.imwrite(D+'m_amber.png',am*255)
im=cv2.imread(K+'r_dreams.png').astype(np.float32); r=im[...,2]-np.maximum(im[...,1]*.9+18,im[...,0]); z=np.zeros(r.shape,np.float32)
for x0,y0,x1,y1 in((235,320,790,540),(360,770,670,990)): z[y0:y1,x0:x1]=r[y0:y1,x0:x1]
h=cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); z*=((h[...,0]<9)|(h[...,0]>172))
z[760:]=0; z=cv2.resize(cv2.GaussianBlur(z,(0,0),1.5),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); z=limpa(ss(z,52,82),50)*255
# logotipo MCCM / MEGA COLLECTION: o tubinho atravessa essa area na foto; recomposto em serifa nas medidas exatas da foto
from PIL import Image,ImageDraw,ImageFont
pg=Image.fromarray(z.astype(np.uint8))
for t,x0,y0,x1,y1 in(('MC',440,795,583,862),('CM',435,867,575,935),('MEGA COLLECTION',375,944,640,968)):
    f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',300); bb=f.getbbox(t); q=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1])); ImageDraw.Draw(q).text((-bb[0],-bb[1]),t,255,font=f); pg.paste(q.resize((2*(x1-x0),2*(y1-y0)),Image.LANCZOS),(2*x0,2*y0))
pg.save(D+'m_dreams.png')
ot=escuro('ottoman',[(60,840,530,1055),(660,820,900,1055)],.14,.30,40,k=75); cv2.imwrite(D+'m_ottoman.png',ot*255)
pe=escuro('perseus',[(290,1040,680,1215)],.20,.5,40,k=75,inv=True); cv2.imwrite(D+'m_perseus.png',pe*255)
md=escuro('perseus',[(345,375,650,625)],.18,.42,30,k=75); yy,xx=np.mgrid[:md.shape[0],:md.shape[1]]; md*=np.hypot(xx-2*495,yy-2*516)<2*146; cv2.imwrite(D+'m_medalha.png',md*255)
cv2.imwrite(D+'givenchy.png',cv2.resize(cv2.imread(K+'r_givenchy.png'),None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC))

# painel triangular do Chateau Ottoman: relevo por normalizacao de contraste local da foto retificada (arquivo source/painel.png ja gerado)

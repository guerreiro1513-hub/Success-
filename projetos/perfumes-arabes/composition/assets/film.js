/* PERFUMES ÁRABES — tudo é função pura do tempo (determinístico, seekável). */
(function(){
// ===== CONFIG (trocar um perfume = trocar o recorte + a linha dele aqui) =====
const WHATSAPP_NUMBER='', STORE='', AUTH='', SHOW_GENDER=true;
const P=[
 {slug:'yara',W:349,H:861,h:760,em:.53,brand:'LATTAFA',name:'Yara',sub:'',gender:'Feminino',notes:'',amp:[-12,12],glass:1,cap:[.70,.02],rim:.22},
 {slug:'asad',W:391,H:898,h:760,em:.59,brand:'LATTAFA',name:'Asad',sub:'',gender:'Masculino',notes:'',amp:[-12,12],glass:0,cap:[.72,.012],rim:.5},
 {slug:'hawas-black',W:509,H:911,h:760,em:.52,brand:'RASASI',name:'Hawas Black',sub:'',gender:'Masculino',notes:'',amp:[-12,12],glass:0,cap:[.64,.03],rim:.5},
 {slug:'cdn-intense',W:580,H:953,h:740,em:.47,brand:'ARMAF',name:'Club de Nuit',sub:'Intense Man',gender:'Masculino',notes:'',amp:[-8,12],glass:0,cap:[.70,.045],rim:.5}];
const FR=1/30, B=60/90, S=[4*B,10*B,16*B,22*B], END=28*B, DUR=24, BND=[...S,END];
const GOLD='#D4AF6A', IVORY='#F5F1E8';
const PAL=[
 {base:'#050505',glow:'#C9A45C',acc:'#8A6A2F',kind:0,a:.30},
 {base:'#2A1416',glow:'#E8B4B0',acc:'#F3E3D3',kind:0,a:.42},
 {base:'#070708',glow:'#C9A45C',acc:'#8A6A2F',kind:0,a:.42},
 {base:'#060607',glow:'#B87333',acc:'#5A3A22',kind:0,a:.46},
 {base:'#0E0F11',glow:'#BFC3C8',acc:'#4A4E55',kind:0,a:.36},
 {base:'#050505',glow:'#C9A45C',acc:'#C9A45C',kind:1,a:.30}];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), pr=(t,a,d)=>cl((t-a)/d);
const out3=x=>1-Math.pow(1-x,3), io2=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2, sin=Math.sin, PI=Math.PI;
const back=x=>1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2);
const $=(h,p)=>{const e=document.createElement('div');e.innerHTML=h.trim();const n=e.firstChild;p&&p.appendChild(n);return n};
const scenes=document.getElementById('scenes'), texts=document.getElementById('texts');

// ===== RIG =====
function rig(cam,p,h,cx,by,row){
 const k=h/p.H, w=(p.W+48)*k, H=(p.H+48)*k, L=cx-w/2, T=by-(p.H+24)*k, o=`${w/2}px ${(p.H+24)*k}px`;
 const u=`assets/${p.slug}.png`, mk=`-webkit-mask-image:url(${u});mask-image:url(${u})`, r={p,k,w,H,h,row};
 const box=`left:${L}px;top:${T}px;width:${w}px;height:${H}px`;
 const fade=row?120:280, g=24*k;
 r.refl=$(`<div class="refl" data-layout-ignore style="left:${L}px;top:${by-g}px;width:${w}px;height:${H}px;filter:blur(2px);opacity:.22;-webkit-mask-image:linear-gradient(#000 ${g}px,transparent ${g+fade}px);mask-image:linear-gradient(#000 ${g}px,transparent ${g+fade}px)"><img src="${u}" alt="" style="width:100%;height:100%;display:block"></div>`,cam);
 r.rimg=r.refl.firstChild;
 r.sh=$(`<div class="shadow" data-layout-ignore style="left:${cx-(row?w*.42:210)}px;top:${by-(row?12:25)}px;width:${row?w*.84:420}px;height:${row?24:50}px;opacity:.45;filter:blur(${row?8:18}px)"></div>`,cam);
 r.el=$(`<div class="rig" data-layout-allow-overflow data-layout-allow-occlusion style="${box};transform-origin:${o}"><img src="${u}" alt="${p.name}"><div class="m rim" style="-webkit-mask-image:url(assets/${p.slug}-rim.png);mask-image:url(assets/${p.slug}-rim.png);background:linear-gradient(100deg,#F6D898,#D4AF6A 40%,#B98C42 60%,#F6D898)"></div><div class="m spec" style="${mk}"><i style="left:0;top:0;width:${row?34:60}px;height:100%;background:linear-gradient(90deg,rgba(255,255,255,0),#fff,rgba(255,255,255,0));opacity:.25"></i></div><div class="m sweep" style="${mk}"><i style="left:0;top:-20%;width:120px;height:140%;background:linear-gradient(90deg,rgba(255,255,255,0),#fff 40%,#D4AF6A 65%,rgba(212,175,106,0));opacity:.30"></i></div></div>`,cam);
 r.img=r.el.children[0];r.rim=r.el.children[1];r.spec=r.el.children[2].firstChild;r.sweep=r.el.children[3].firstChild;
 if(!row)r.spark=$(`<svg class="spark" data-layout-ignore viewBox="-12 -12 24 24" style="left:${w*0+24*k+p.W*k*p.cap[0]-12}px;top:${24*k+p.H*k*p.cap[1]-12}px;width:24px;height:24px"><path d="M0-12Q1.2-1.2 12 0Q1.2 1.2 0 12Q-1.2 1.2-12 0Q-1.2-1.2 0-12Z" fill="#FFF6DF"/></svg>`,r.el);
 return r}
function pose(r,ang,sc,y,op,extra){ // extra:{x,blur,lit,rim,phase,sweep}
 const e=extra||{}, ey=r.h*.4, tf=`translate(${e.x||0}px,${y-ey}px) perspective(1400px) translateY(${ey}px) rotateY(${ang}deg) scale(${sc})`;
 r.el.style.transform=tf; r.el.style.opacity=op; r.el.style.filter=e.blur?`blur(${e.blur}px)`:'none'; r.el.dataset.angle=ang.toFixed(3);
 r.img.style.filter=e.lit!=null&&e.lit<1?`brightness(${e.lit})`:'none'; r.rim.style.opacity=e.rim!=null?e.rim:r.p.rim;
 r.refl.style.opacity=.22*op*(e.lit!=null?Math.max(e.lit,.35):1);
 r.rimg.style.transformOrigin='50% 50%';
 r.rimg.style.transform=`translate(${e.x||0}px,${y*-.6}px) perspective(1400px) rotateY(${ang}deg) scale(1,-1)`;
 r.sh.style.opacity=.45*op;
 const sw=r.row?34:60, n=cl(-ang/12,-1.2,1.2); r.spec.style.transform=`translateX(${r.w/2-sw/2+n*r.w*.62}px)`; r.spec.style.opacity=.25*(e.lit!=null?e.lit:1);
 const q=e.sweep==null?-1:e.sweep; r.sweep.style.opacity=q>0&&q<1?.30:0; r.sweep.style.transform=`translateX(${-240+cl(q)*(r.w+360)}px) skewX(-18deg)`;
}
// ===== PÓDIO (gira de verdade: 12 raios + brilho cônico, 0,25 volta/s) =====
function podium(cam){const c=$(`<canvas class="pod" data-layout-ignore width="720" height="300" style="left:180px;top:1240px"></canvas>`,cam);return c.getContext('2d')}
function drawPod(x,glass,t){
 const cx=360,cy=100,rx=280,ry=60,h=70,rot=2*PI*.25*t; x.clearRect(0,0,720,300);
 const side=(R,r2,y0,y1)=>{x.beginPath();x.ellipse(cx,y0,R,R*ry/rx,0,0,PI);x.lineTo(cx-r2,y1);x.ellipse(cx,y1,r2,r2*ry/rx,0,PI,0,true);x.closePath()};
 let g;
 if(glass){ // haste de vidro
  g=x.createLinearGradient(cx-60,0,cx+60,0);[[0,'rgba(255,240,230,.30)'],[.2,'rgba(255,240,230,.05)'],[.45,'rgba(255,250,245,.32)'],[.6,'rgba(255,240,230,.06)'],[1,'rgba(255,240,230,.36)']].forEach(s=>g.addColorStop(...s));
  x.fillStyle=g;x.beginPath();x.moveTo(cx-62,cy+ry-6);x.quadraticCurveTo(cx-20,cy+ry+40,cx-24,cy+200);x.lineTo(cx+24,cy+200);x.quadraticCurveTo(cx+20,cy+ry+40,cx+62,cy+ry-6);x.closePath();x.save();x.globalAlpha=1;x.fill();x.restore();
  g=x.createLinearGradient(0,cy+150,0,cy+200);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,1)');x.save();x.globalCompositeOperation='destination-out';x.fillStyle=g;x.fillRect(cx-80,cy+150,160,60);x.restore();
  side(rx,rx-4,cy,cy+20)}else side(rx,rx-22,cy,cy+h);
 g=x.createLinearGradient(cx-rx,0,cx+rx,0);
 (glass?[[0,'rgba(255,235,225,.50)'],[.12,'rgba(255,235,225,.12)'],[.5,'rgba(255,235,225,.26)'],[.86,'rgba(255,235,225,.10)'],[1,'rgba(255,235,225,.48)']]:[[0,'#0b0a09'],[.10,'#4a3d28'],[.2,'#12100d'],[.5,'#1b1814'],[.8,'#0d0c0b'],[.92,'#3b3020'],[1,'#080707']]).forEach(s=>g.addColorStop(...s));
 x.fillStyle=g;x.fill();
 // marcas na lateral, presas ao mesmo giro
 for(let i=0;i<24;i++){const a=rot+i*PI/12,s=sin(a);if(s<=.05)continue;const X=cx+rx*Math.cos(a),Y=cy+ry*s;x.strokeStyle=`rgba(212,175,106,${.22*s})`;x.lineWidth=2;x.beginPath();x.moveTo(X,Y+2);x.lineTo(glass?X:cx+(rx-22)*Math.cos(a),Y+(glass?18:h-3));x.stroke()}
 x.save();x.translate(cx,cy);x.scale(1,ry/rx);x.beginPath();x.arc(0,0,rx,0,2*PI);x.clip();
 g=x.createRadialGradient(0,0,20,0,0,rx);if(glass){g.addColorStop(0,'rgba(60,34,34,.55)');g.addColorStop(1,'rgba(255,232,222,.22)')}else{g.addColorStop(0,'#1c1916');g.addColorStop(1,'#0a0908')}x.fillStyle=g;x.fillRect(-rx,-rx,2*rx,2*rx);
 const c=x.createConicGradient(rot,0,0),w=glass?.50:.42;[[0,w],[.09,0],[.41,0],[.5,w*.7],[.59,0],[.91,0],[1,w]].forEach(s=>c.addColorStop(s[0],`rgba(255,226,170,${s[1]})`));x.fillStyle=c;x.fillRect(-rx,-rx,2*rx,2*rx);
 for(let i=0;i<12;i++){const a=rot+i*PI/6;x.strokeStyle='rgba(212,175,106,.26)';x.lineWidth=2.4;x.beginPath();x.moveTo(70*Math.cos(a),70*sin(a));x.lineTo(rx*Math.cos(a),rx*sin(a));x.stroke()}
 x.restore();x.strokeStyle='rgba(212,175,106,.7)';x.lineWidth=2;x.beginPath();x.ellipse(cx,cy,rx-1,ry-1,0,0,2*PI);x.stroke();
}
function bar(cam){return $(`<div class="pod" data-layout-ignore style="left:30px;top:1150px;width:1020px;height:125px"><div style="position:absolute;left:0;top:0;width:1020px;height:60px;clip-path:polygon(3% 0,97% 0,100% 100%,0 100%);background:linear-gradient(90deg,#0b0a09,#2c2519 25%,#14110d 50%,#2c2519 75%,#0b0a09)"></div><div style="position:absolute;left:0;top:60px;width:1020px;height:65px;border-top:2px solid rgba(212,175,106,.7);background:linear-gradient(90deg,#0a0908,#3b3020 12%,#12100d 30%,#1d1914 50%,#12100d 70%,#3b3020 88%,#0a0908)"></div></div>`,cam)}
// ===== TEXTO (linha de base exata pelas métricas de cada fonte) =====
const ASC={d:.8185,l:.8585};
function tx(parent,s,{f='l',sz,y,ls=0,c=IVORY,it=0,split=0,w=0}){const e=$(`<div class="t ${f}${it?' it':''}" style="font-size:${sz}px;top:${y-ASC[f]*sz}px;letter-spacing:${ls}em;color:${c};${w?`font-weight:${w};`:''}padding-left:${ls}em"></div>`,parent);
 if(split){[...s].forEach(ch=>{const b=document.createElement('b');b.textContent=ch;e.appendChild(b)})}else e.textContent=s;return e}
const layer=()=>$('<div style="position:absolute;inset:0"></div>',texts);
// linha dos quatro (gancho e tela final)
const RH=Math.floor((960-72)/P.reduce((a,p)=>a+p.W/p.H,0));
function row(cam){bar(cam);let x=540-(P.reduce((a,p)=>a+p.W/p.H*RH,0)+72)/2;return P.map(p=>{const w=p.W/p.H*RH,r=rig(cam,p,RH,x+w/2,1180,true);x+=w+24;return r})}
const SC=[];
for(let i=0;i<6;i++){const s={el:$('<div class="scene"></div>',scenes)};s.cam=$('<div class="cam"></div>',s.el);SC.push(s)}
SC[0].rigs=row(SC[0].cam);SC[5].rigs=row(SC[5].cam);
{const L=layer();SC[0].txt=L;SC[0].h1=tx(L,'PERFUMES ÁRABES',{f:'d',sz:82,y:860,ls:.08,c:GOLD,split:1});SC[0].h2=tx(L,'sob encomenda',{f:'d',sz:60,y:950,it:1})}
P.forEach((p,i)=>{const s=SC[i+1];s.p=p;s.ey=1340-p.h*(1-p.em);s.cam.style.transformOrigin=`540px ${s.ey}px`;s.pod=podium(s.cam);s.rig=rig(s.cam,p,p.h,540,1340,false);
 const L=s.txt=layer();s.brand=tx(L,p.brand,{sz:30,y:300,ls:.42,c:GOLD});s.name=tx(L,p.name,{f:'d',sz:112,y:410,split:1});
 if(p.sub)s.sub=tx(L,p.sub,{sz:34,y:462,ls:.30,c:'rgba(245,241,232,.8)'});
 const g=[SHOW_GENDER&&p.gender,p.notes].filter(Boolean).join(' · ');if(g)s.gen=tx(L,g,{sz:30,y:p.sub?512:470,ls:.12,c:'rgba(245,241,232,.8)'});
 s.tag=$(`<div class="t l" style="top:${1515-34}px;height:68px;font-size:30px"><span class="pill" style="line-height:36px">Sob encomenda</span></div>`,L);s.pill=s.tag.firstChild});
{const s=SC[5],L=s.txt=layer();s.e=[[tx(L,'PERFUMES ÁRABES',{f:'d',sz:82,y:380,ls:.08,c:GOLD}),.4],[tx(L,'Sob encomenda',{f:'d',sz:58,y:465,it:1}),.7],[tx(L,'Peça pelo WhatsApp',{sz:40,y:1330}),1.0]];
 if(AUTH)s.e.push([tx(L,AUTH,{sz:28,y:540,ls:.2,c:'rgba(245,241,232,.7)'}),.85]);
 if(WHATSAPP_NUMBER){const e=tx(L,'',{sz:54,y:1415,c:GOLD,w:700});e.innerHTML=`<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="${GOLD}" stroke-width="1.5" style="vertical-align:-2px;margin-right:16px"><path d="M5 3h4l2 5-3 2a12 12 0 0 0 6 6l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/></svg>${WHATSAPP_NUMBER}`;s.e.push([e,1.2])}
 if(STORE)s.e.push([tx(L,STORE,{sz:30,y:1485,c:'rgba(245,241,232,.7)'}),1.4])}

// ===== FUNDO (shader): blobs, faixa de luz, fumaça, piso com grade, vinheta, grão =====
const gl=document.getElementById('bg').getContext('webgl',{preserveDrawingBuffer:true,antialias:false,alpha:false});
// passe 1 (270x480): luz, fumaça e halo, guardados em raiz quadrada · passe 2 (1080x1920): piso, grade, vinheta e grão
const F1=`precision highp float;uniform float t;uniform vec3 bA,gA,aA,rA;uniform vec4 pA;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float bl(vec2 p,vec2 c,float r){vec2 d=(p-c)/r;return exp(-dot(d,d)*2.6);}
// p: x=intensidade y=tipo(0/1) z=zoom w=semente · r: x=altura do halo y=forca z=linha
vec3 upper(vec2 q,vec3 b,vec3 g,vec3 a,vec4 p,vec3 r){float s=p.w*7.;
 vec3 c=b;if(p.y>.5){float v=q.y/1920.;c=v<.5?mix(vec3(.0196),vec3(.102,.0745,.0275),v*2.):mix(vec3(.102,.0745,.0275),vec3(.227,.165,.0627),v*2.-1.);}
 c+=g*p.x*.62*bl(q,vec2(180.+90.*sin(t*.33+s),520.+80.*cos(t*.29+s)),760.);
 c+=a*p.x*.80*bl(q,vec2(930.+80.*sin(t*.37+s*2.),980.+90.*sin(t*.31+s)),700.);
 c+=g*p.x*.34*bl(q,vec2(620.+100.*cos(t*.27+s),180.+60.*sin(t*.35)),620.);
 float d=dot(q-vec2(540.,960.),vec2(.80,.60)),o=(fract(t/6.+p.w*.37)-.5)*3000.;float w=(d-o)/170.;float w2=(d-o-330.)/70.;c+=g*p.x*(.42*exp(-w*w)+.22*exp(-w2*w2));
 vec2 m=vec2(q.x/300.,(q.y+20.*t)/420.);float k=fb(m+vec2(fb(m*1.3+s),fb(m*1.1-s+4.))*1.5);k=smoothstep(.42,.86,k)*smoothstep(1500.,900.,q.y)*smoothstep(60.,500.,q.y);c+=mix(g,vec3(1),.35)*k*.12*1.6;
 vec2 e=(q-vec2(540.,r.x))/vec2(r.z,520.);float l=1.-clamp(length(e),0.,1.);c+=mix(a,g,.45)*r.y*l*l*.70;
 return c;}
void main(){vec2 q=vec2(gl_FragCoord.x,480.-gl_FragCoord.y)*4.;gl_FragColor=vec4(sqrt(clamp(upper(q,bA,gA,aA,pA,rA)/1.5,0.,1.)),1.);}`;
const FS=`precision highp float;uniform float t,split;uniform sampler2D xA,xB;uniform float zA,zB;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 up(sampler2D x,vec2 q){vec3 c=texture2D(x,vec2(q.x/1080.,1.-q.y/1920.)).rgb;return c*c*1.5;}
vec3 sc(vec2 f,sampler2D x,float zo){vec2 c0=vec2(540.,960.);
 vec2 q=c0+(f-c0)/(1.+(zo-1.)*.3);vec2 z=c0+(f-c0)/(1.+(zo-1.)*.6);vec3 c;
 if(z.y<1260.)c=up(x,q);
 else{float y=z.y-1260.;vec3 u=up(x,vec2(q.x,1260.-y*1.15));c=u*mix(.42,.10,clamp(y/660.,0.,1.));
  float Z=1./(y+26.);float gx=(z.x-540.)*Z*9.;float gy=Z*2600.;float ax=abs(fract(gx-.5)-.5)/(9.*Z),ay=abs(fract(gy-.5)-.5)/(2600.*Z*Z);
  float ln=max(1.-smoothstep(.4,1.5,ax),(1.-smoothstep(.4,1.5,ay)));c+=vec3(.83,.69,.42)*ln*.13*smoothstep(0.,120.,y);}
 c+=vec3(.83,.69,.42)*.10*exp(-abs(z.y-1260.)/2.2);
 c=(c-.10)*1.05+.10;return max(c,0.);}
void main(){vec2 f=vec2(gl_FragCoord.x,1920.-gl_FragCoord.y);float s=dot(f-vec2(540.,960.),vec2(.6,-.8));
 vec3 c=s<split?sc(f,xB,zB):sc(f,xA,zA);
 vec2 v=(f-vec2(540.,960.))/vec2(540.,960.);c*=1.-.15*smoothstep(.35,1.45,length(v));
 float gr=h(f+vec2(mod(t*30.,97.)*13.7,mod(t*30.,89.)*7.3))-.5;c+=gr*.028*(.55+.45*clamp(dot(c,vec3(.5))*3.,0.,1.));
 gl_FragColor=vec4(c,1.);}`;
const prog=(fs,names)=>{const sh=(ty,s)=>{const o=gl.createShader(ty);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o};
 const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);const u={p};names.forEach(k=>u[k]=gl.getUniformLocation(p,k));return u};
const U1=prog(F1,['t','bA','gA','aA','rA','pA']),U2=prog(FS,['t','split','xA','xB','zA','zB']);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const TX=[0,1].map(u=>{const x=gl.createTexture();gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,x);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,270,480,0,gl.RGBA,gl.UNSIGNED_BYTE,null);[['MIN_FILTER','LINEAR'],['MAG_FILTER','LINEAR'],['WRAP_S','CLAMP_TO_EDGE'],['WRAP_T','CLAMP_TO_EDGE']].forEach(([k,v])=>gl.texParameteri(gl.TEXTURE_2D,gl['TEXTURE_'+k],gl[v]));
 const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,x,0);return{x,f}});
const rgb=x=>[1,3,5].map(i=>parseInt(x.substr(i,2),16)/255);
const c0=(e,o)=>{e.style.opacity=o};

// ===== DESENHO DO QUADRO t =====
const bg=[...Array(6)].map(()=>({z:1,k:1,r:[800,0,520]}));
function drawRow(i,t,hook){const s=SC[i];
 const cam=hook?1+.06*pr(t,.6,S[0]-.6):1+.02*pr(t,0,DUR-END);s.cam.style.transformOrigin='540px 960px';s.cam.style.transform=`scale(${cam})`;
 s.rigs.forEach((r,j)=>{const a=6*sin(2*PI*(t-j*.25)/4),q=hook?1:out3(pr(t,j*.06-.13,.6));
  let ex={lit:hook?.12:1,rim:hook?.95:.42},op=q,ang=a;
  if(hook){const o=pr(t,S[0]-10*FR,6*FR);if(o>0){ang=a+(14-a)*o;ex.x=-80*o;ex.blur=6*o;op=1-o}}
  pose(r,ang,1,hook?0:40*(1-q),op,ex)});
 bg[i]={z:cam,k:hook?1:.6+.4*pr(t,0,.6),r:[930,hook?.75:.85,640]}}
function drawPerf(i,t){const s=SC[i],p=s.p,push=1+.04*cl(t/4);
 const up=io2(pr(t,1.6,.4)),dn=io2(pr(t,2.4,.3)),mac=up-dn; // sobe .30-.40, segura .40, volta
 const br=1+.025*(1-Math.cos(2*PI*t/4))/2, cam=Math.min(push+(1.22/br-push)*mac,1.22/br);
 s.cam.style.transform=`scale(${cam})`;s.el.dataset.zoom=(cam*br).toFixed(4);
 const mid=(p.amp[0]+p.amp[1])/2,A=(p.amp[1]-p.amp[0])/2,sw=x=>mid+A*sin(2*PI*(x-1.4)/4)*1-mid*Math.cos(2*PI*(x-1.4)/4)*1; let a=cl(sw(t),p.amp[0],p.amp[1]);
 const q=out3(pr(t,-5*FR,.5+5*FR)),o=pr(t,4-10*FR,6*FR);let ex={sweep:t>=2.8&&t<3.5?(t-2.8)/.7:-1},op=q*(1-o);
 if(o>0){a=a+(14-a)*o;ex.x=-80*o;ex.blur=6*o}
 pose(s.rig,a,br,60*(1-q),op,ex);
 const k=pr(t,3.38,.3);s.rig.spark.style.opacity=k>0&&k<1?sin(PI*k):0;s.rig.spark.style.transform=`rotate(${k*45}deg) scale(${.4+.6*sin(PI*k)})`;
 drawPod(s.pod,p.glass,t);
 const of=1-pr(t,4-10*FR,.2);
 s.brand.style.clipPath=`inset(-20px ${100-100*pr(t,.4,.4)}% -20px 0)`;c0(s.brand,of);
 [...s.name.children].forEach((b,j)=>{const x=out3(pr(t,.55+j*.03,.5));b.style.opacity=x*of;b.style.transform=`translateY(${12*(1-x)}px)`});
 if(s.sub)c0(s.sub,pr(t,.7,.3)*of);
 if(s.gen)c0(s.gen,pr(t,.8,.3)*of*(1-pr(t,1.55,.15)+pr(t,2.62,.15)));
 const g=pr(t,.95,.25);c0(s.pill,g*of);s.pill.style.transform=`scale(${.9+.1*back(g)})`;
 bg[i]={z:cam,k:.55+.45*pr(t,0,.5),r:[1340-p.h*.55,.95*(.6+.4*pr(t,0,.5)),520]}}
const NX=.6,NY=-.8;
function half(p,after){const n=[-NY,NX],a=[540+NX*p,960+NY*p],d=after?6000:-6000,q=(k,m)=>`${a[0]+n[0]*k+NX*m}px ${a[1]+n[1]*k+NY*m}px`;return`polygon(${q(-4000,0)},${q(4000,0)},${q(4000,d)},${q(-4000,d)})`}
function streak(e,p,o){e.style.opacity=o;e.style.transform=`translate(${NX*p}px,${NY*p}px) rotate(${Math.atan2(NX,-NY)}rad)`}
function draw(t){
 let i=0;while(i<5&&t>=BND[i]-1e-4)i++;const st=x=>x?BND[x-1]:0;
 const b=BND[i],fr=b!=null?(t-(b-10*FR))/FR:-1,tr=i<5&&fr>=-1e-3,w=tr?-1230+2460*cl(fr/8):-1e4;
 SC.forEach((s,j)=>{const on=j===i||(tr&&j===i+1);s.el.style.display=on?'block':'none';s.txt.style.display=on?'block':'none';if(!on)return;
  j===0?drawRow(0,t,true):j===5?drawRow(5,t-END,false):drawPerf(j,t-st(j));s.el.style.clipPath=tr?half(w,j===i):'none'});
 // gancho
 const h=SC[0],ho=1-pr(t,S[0]-10*FR,.2);
 if(i===0){[...h.h1.children].forEach((e,j)=>{const x=pr(t,.3+j*.04,.35);e.style.opacity=x*ho;e.style.filter=x>0&&x<1?`blur(${8*(1-x)}px)`:'none'});c0(h.h2,pr(t,.9,.3)*ho)}
 if(i>=4)SC[5].e.forEach(([e,a])=>{const x=out3(pr(t-END,a,.3));c0(e,x);e.style.transform=`translateY(${10*(1-x)}px)`});
 document.getElementById('black').style.opacity=1-io2(pr(t,.45,.75));
 streak(document.getElementById('resid'),-120,t<2?.95*pr(t,.2,.25)*(1-pr(t,.5,1.2)):0);
 if(t<.6)streak(document.getElementById('streak'),-1230+2460*(t/.6),1);else streak(document.getElementById('streak'),w,tr&&fr>0&&fr<8?1:0);
 document.getElementById('out').style.opacity=pr(t,DUR-.4,.4-FR);
 gl.useProgram(U1.p);gl.viewport(0,0,270,480);gl.uniform1f(U1.t,t);
 const low=(k,j)=>{const p=PAL[j],g=bg[j];gl.activeTexture(gl.TEXTURE0+k);gl.bindTexture(gl.TEXTURE_2D,null);gl.bindFramebuffer(gl.FRAMEBUFFER,TX[k].f);gl.uniform3fv(U1.bA,rgb(p.base));gl.uniform3fv(U1.gA,rgb(p.glow));gl.uniform3fv(U1.aA,rgb(p.acc));gl.uniform4f(U1.pA,p.a*g.k,p.kind,g.z,j);gl.uniform3fv(U1.rA,g.r);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindTexture(gl.TEXTURE_2D,TX[k].x)};
 const j=Math.min(5,i+1);low(0,i);if(tr)low(1,j);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.useProgram(U2.p);gl.viewport(0,0,1080,1920);gl.uniform1f(U2.t,t);gl.uniform1f(U2.split,w);gl.uniform1i(U2.xA,0);gl.uniform1i(U2.xB,1);gl.uniform1f(U2.zA,bg[i].z);gl.uniform1f(U2.zB,bg[j].z);gl.drawArrays(gl.TRIANGLES,0,3);
}
window.__draw=draw;
const st={_t:0,get t(){return this._t},set t(v){this._t=v;draw(v)}};
const tl=gsap.timeline({paused:true});tl.to(st,{t:DUR,duration:DUR,ease:'none'},0);
draw(0);window.__timelines=window.__timelines||{};window.__timelines.main=tl;
})();

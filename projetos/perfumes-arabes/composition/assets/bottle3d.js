/* Frascos em 3D real (WebGL): malha + foto projetada. De frente (angulo 0) a cor e' a da foto, sem luz somada. */
window.Bottle3D=(function(){
const cv=document.createElement('canvas');cv.width=1320;cv.height=1280;
const gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:true,preserveDrawingBuffer:true});gl.getExtension('OES_element_index_uint');gl.getExtension('OES_standard_derivatives');
const VS=`attribute vec3 p,n;attribute vec2 u;attribute float m;uniform float a,D,E,mir;uniform vec4 V;varying vec2 U;varying vec3 N,N0,W;varying float M;
void main(){float c=cos(a),s=sin(a);vec3 q=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);N=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c);N0=n;W=q;U=u;M=m;
 float y=mir>.5?-q.y:q.y,k=D/(D-q.z);vec2 r=vec2(q.x*k,E+(y-E)*k);float w=D-q.z;float n1=D-420.,f1=D+420.;gl_Position=vec4((r*V.xy+V.zw)*w,(f1+n1)/(f1-n1)*w-2.*f1*n1/(f1-n1),w);}`;
const FSH=`precision highp float;uniform sampler2D T;uniform float D,E,lit,glass,rim,fl;varying vec2 U;varying vec3 N,N0,W;varying float M;
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float L(vec3 n){return .62+.34*max(dot(n,normalize(vec3(-.45,.35,.85))),0.)+.16*max(dot(n,normalize(vec3(.9,.1,.35))),0.);}
float band(float x,float c,float w){float d=(x-c)/w;return exp(-d*d);}
float env(vec3 n,vec3 v){vec3 r=reflect(-v,n);float z=atan(r.x,r.z);float e=.95*band(z,-1.05,.20)+.75*band(z,1.25,.15)+.22*band(z,.35,.55);return e*smoothstep(-.75,.1,r.y)*(1.-.75*smoothstep(.45,.95,abs(r.y)));}
void main(){vec3 n=normalize(N),o=normalize(N0),v=normalize(vec3(0,E,D)-W);if(dot(n,v)<0.){if(glass>.5)discard;n=-n;}
 vec4 t=texture2D(T,U);vec3 c=t.rgb;c*=clamp(L(n)/L(vec3(o.xy,abs(o.z))),.6,1.16);float lu=dot(c,vec3(.3,.6,.1));
 float s=max(env(n,v)-env(normalize(vec3(o.xy+1e-3,abs(o.z)+1e-3)),vec3(0,0,1)),0.);vec3 g=vec3(1.,.90,.74);float al=1.;
 float f=pow(1.-clamp(dot(n,v),0.,1.),3.);
 if(glass>.5){al=clamp(t.a*.92*mix(.60,1.,smoothstep(.25,.85,abs(o.z))),0.,1.);c+=g*s*.34;al*=M;al=max(al,s*.4+f*.45);c+=vec3(.55,.58,.62)*f*.30;}
 else c+=mix(g,c*2.4+.15,.55)*s*M*.85*(1.-.62*lu);
 c*=lit;c+=vec3(.95,.74,.42)*pow(1.-clamp(dot(n,v),0.,1.),2.2)*rim*(n.x*.35+.75);
 gl_FragColor=vec4(clamp(c+(hs(gl_FragCoord.xy)-.5)/255.,0.,1.)*al,al);}`;
const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o};
const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FSH));['p','n','u','m'].forEach((k,i)=>gl.bindAttribLocation(pr,i,k));gl.linkProgram(pr);gl.useProgram(pr);
const u={};['a','D','E','mir','V','lit','glass','rim','T'].forEach(k=>u[k]=gl.getUniformLocation(pr,k));[0,1,2,3].forEach(i=>gl.enableVertexAttribArray(i));
const buf=(ty,b)=>{const x=gl.createBuffer(),r=Uint8Array.from(atob(b),c=>c.charCodeAt(0));gl.bindBuffer(ty,x);gl.bufferData(ty,r,gl.STATIC_DRAW);return x};
// media do desfoque de giro em ponto flutuante (somar em 8 bits criava degraus de cor)
const NS=8,pa=gl.createProgram();gl.attachShader(pa,sh(gl.VERTEX_SHADER,'attribute vec2 p;varying vec2 U;uniform vec2 K;void main(){U=(p*.5+.5)*K;gl_Position=vec4(p,0,1);}'));
gl.attachShader(pa,sh(gl.FRAGMENT_SHADER,`precision highp float;varying vec2 U;uniform sampler2D S[8];uniform float n;void main(){vec4 a=texture2D(S[0],U)+texture2D(S[1],U)+texture2D(S[2],U)+texture2D(S[3],U);if(n>4.5)a+=texture2D(S[4],U)+texture2D(S[5],U)+texture2D(S[6],U)+texture2D(S[7],U);gl_FragColor=a/n;}`));
gl.bindAttribLocation(pa,0,'p');gl.linkProgram(pa);gl.useProgram(pa);const uK=gl.getUniformLocation(pa,'K'),uN=gl.getUniformLocation(pa,'n');gl.uniform1iv(gl.getUniformLocation(pa,'S'),[1,2,3,4,5,6,7,0].map((x,i)=>i<7?i+1:0));
const tri=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,tri);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
const st=[...Array(NS)].map(()=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1320,1280,0,gl.RGBA,gl.UNSIGNED_BYTE,null);[[10241,9728],[10240,9728],[10242,33071],[10243,33071]].forEach(([k,v])=>gl.texParameteri(gl.TEXTURE_2D,k,v));return t});
const M={},SX={'yara':1.052,'asad':1.064,'hawas-black':1.028,'cdn-intense':1.03}; // compensa a perspectiva: de frente, largura/altura igual a' da foto

async function load(imgs){for(const s in GEO){const g=GEO[s],tx=gl.createTexture(),im=imgs[s];gl.bindTexture(gl.TEXTURE_2D,tx);
  const c=document.createElement('canvas');c.width=c.height=2048;const x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(im,0,0,2048,2048);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  const an=gl.getExtension('EXT_texture_filter_anisotropic');an&&gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,8);
  M[s]={H:g.H,tx,parts:g.parts.map(q=>({glass:q.k==='glass',v:buf(gl.ARRAY_BUFFER,q.v),i:buf(gl.ELEMENT_ARRAY_BUFFER,q.i),n:q.n}))}}}
// desenha no contexto 2D x (w x h); k=px por unidade; base = linha do chao em px a partir do topo
function draw(x,s,w,h,k,base,ang,o){const m=M[s];x.clearRect(0,0,w,h);if(!m)return;const E=m.H*.60,D=m.H*4,ns=o.samples||1;
 gl.viewport(0,cv.height-h,w,h);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,cv.height-h,w,h);gl.enable(gl.DEPTH_TEST);gl.useProgram(pr);
 gl.uniform1f(u.D,D);gl.uniform1f(u.E,E);gl.uniform1f(u.mir,o.mir?1:0);gl.uniform4f(u.V,2*k/w*(SX[s]||1),2*k/h,0,1-2*base/h);gl.uniform1f(u.lit,o.lit==null?1:o.lit);gl.uniform1f(u.rim,o.rim||0);
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,m.tx);gl.uniform1i(u.T,0);
 
 for(let j=0;j<ns;j++){const a=(ang+(o.dang||0)*(ns>1?(j/(ns-1)-.5):0))*Math.PI/180;gl.clearColor(0,0,0,0);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform1f(u.a,a);
  for(const q of m.parts){gl.uniform1f(u.glass,q.glass?1:0);if(q.glass){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false)}else{gl.disable(gl.BLEND);gl.depthMask(true)}
   gl.bindBuffer(gl.ARRAY_BUFFER,q.v);gl.vertexAttribPointer(0,3,gl.FLOAT,false,36,0);gl.vertexAttribPointer(1,3,gl.FLOAT,false,36,12);gl.vertexAttribPointer(2,2,gl.FLOAT,false,36,24);gl.vertexAttribPointer(3,1,gl.FLOAT,false,36,32);
   gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,q.i);gl.drawElements(gl.TRIANGLES,q.n,gl.UNSIGNED_INT,0)}
  if(ns>1){gl.bindTexture(gl.TEXTURE_2D,st[j]);gl.copyTexSubImage2D(gl.TEXTURE_2D,0,0,0,0,cv.height-h,w,h);gl.bindTexture(gl.TEXTURE_2D,m.tx)}}
 if(ns>1){gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.useProgram(pa);gl.uniform2f(uK,w/1320,h/1280);gl.uniform1f(uN,ns);for(let j=0;j<8;j++){gl.activeTexture(gl.TEXTURE0+(j<7?j+1:0));gl.bindTexture(gl.TEXTURE_2D,st[j])}
  [1,2,3].forEach(i=>gl.disableVertexAttribArray(i));gl.bindBuffer(gl.ARRAY_BUFFER,tri);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.drawArrays(gl.TRIANGLES,0,3);[1,2,3].forEach(i=>gl.enableVertexAttribArray(i));gl.activeTexture(gl.TEXTURE0)}
 x.drawImage(cv,0,0,w,h,0,0,w,h)}
return{load,draw,M}})();

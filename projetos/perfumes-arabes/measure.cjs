// medicoes de QA na composicao: angulo, zoom, caixas de texto x zonas proibidas, topo dos frascos
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/composition/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForFunction(()=>!!(window.__timelines&&__timelines.main),null,{polling:200});await p.evaluate(()=>{window.Q=[];Bottle3D.draw=()=>{}});
const r=await p.evaluate(()=>{let A=0,Z=0,bad={},ov={},f=0;const O={};const vis=e=>{let o=1;while(e&&e.id!=='root'){const c=getComputedStyle(e);if(c.display==='none')return 0;o*=+c.opacity;e=e.parentElement}return o};
 HTMLCanvasElement.prototype.getContext;const T=[...document.querySelectorAll('.t')];
 const gl=document.getElementById('bg').getContext('webgl');gl.drawArrays=()=>{};
 for(let k=0;k<720;k+=2){__timelines.main.seek(k/30);f++;
  const R=[...document.querySelectorAll('.rig')].filter(e=>vis(e)>.05);R.forEach(e=>A=Math.max(A,Math.abs(+e.dataset.angle)));
  document.querySelectorAll('.scene').forEach(s=>{if(s.style.display!=='none'&&s.dataset.zoom)Z=Math.max(Z,+s.dataset.zoom)});
  T.forEach(e=>{const ch=[...e.children].filter(c=>c.tagName!=='svg');const v=ch.length?vis(ch[0]):vis(e);if(v<.05)return;const g=document.createRange();g.selectNodeContents(e);const q=g.getBoundingClientRect(),sz=parseFloat(getComputedStyle(e).fontSize),n=e.textContent,x0=q.left+0,x1=q.right;const top=e.getBoundingClientRect().top+sz*.18,bot=e.getBoundingClientRect().top+sz*.86;
   O[n]=[Math.round(x0),Math.round(x1),Math.round(top),Math.round(bot)];if(x0<60||x1>960||top<230||bot>1560)bad[n]=O[n];
   if(k/30>2.3)R.forEach(o=>{const i=o.getBoundingClientRect(),pad=i.height*(1.13-1.04)/1.22;if(i.top+pad<bot&&i.bottom-pad*1.6>top&&i.left+pad<x1&&i.right-pad>x0)ov[n+' @'+(k/30).toFixed(2)]=Math.round(bot-i.top-pad)})})}
 const H={};[[4.5,1],[8.6,2],[12.7,3],[16.8,4]].forEach(([t,i])=>{__timelines.main.seek(t);const e=[...document.querySelectorAll('.scene')][i].querySelector('.rig'),q=e.getBoundingClientRect();H[t]={ang:e.dataset.angle,topo:Math.round(q.top+q.height*.026)}});
 return{f,maxAng:A,maxZoom:Z,bad,ov,O,H}});console.log(JSON.stringify(r,null,1));await b.close()})()

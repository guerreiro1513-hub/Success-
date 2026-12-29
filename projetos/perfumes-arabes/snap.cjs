// quadros de conferencia: node snap.cjs <saida> t1 t2 ...
const {chromium}=require('playwright');(async()=>{const[o,...T]=process.argv.slice(2);const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));await p.goto('file://'+__dirname+'/composition/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForFunction(()=>!!(window.__timelines&&__timelines.main),null,{timeout:40000,polling:200});
for(const t of T){const s=Date.now();await p.evaluate(t=>{__timelines.main.seek(+t)},t);await p.screenshot({path:`${o}/s_${t}.png`});console.log(t,Date.now()-s,'ms')}
await b.close()})()

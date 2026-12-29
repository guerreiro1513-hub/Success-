// captura quadro a quadro em paralelo: node captura.cjs <pasta> <parte> <partes>   (retoma de onde parou)
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const[o,k,n]=process.argv.slice(2);const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});
await p.goto('file://'+__dirname+'/composition/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForFunction(()=>!!(window.__timelines&&__timelines.main),null,{polling:200,timeout:90000});
const c=await p.context().newCDPSession(p);for(let f=+k;f<720;f+=+n){const a=`${o}/f_${String(f).padStart(4,'0')}.png`;if(fs.existsSync(a))continue;
 await p.evaluate(t=>new Promise(r=>{__timelines.main.seek(t);requestAnimationFrame(()=>requestAnimationFrame(r))}),f/30);
 const{data}=await c.send('Page.captureScreenshot',{format:'png',optimizeForSpeed:true});fs.writeFileSync(a+'.tmp',Buffer.from(data,'base64'));fs.renameSync(a+'.tmp',a)}
await b.close()})()

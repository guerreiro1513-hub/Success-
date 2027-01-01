// node render3d.cjs <pasta web com node_modules> <saida> <cena:segundos ou cena@t,t> ...
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [web,out,...jobs]=process.argv.slice(2);
const raiz={'/nm/':path.join(web,'node_modules/'),'/w/':web+'/','/t/':__dirname+'/'},tipo={'.js':'text/javascript','.html':'text/html','.svg':'image/svg+xml'};
const srv=http.createServer((q,p)=>{for(const k in raiz)if(q.url.startsWith(k)){const f=raiz[k]+q.url.slice(k.length);if(fs.existsSync(f)){p.writeHead(200,{'content-type':tipo[path.extname(f)]||'application/octet-stream'});return p.end(fs.readFileSync(f))}}p.writeHead(404);p.end()}).listen(0,async()=>{
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const url=`http://127.0.0.1:${srv.address().port}/t/cena.html`;
  await Promise.all(jobs.map(async j=>{const at=j.includes('@'),[n,a]=j.split(at?'@':':');const ts=at?a.split(',').map(Number):[...Array(Math.round(a*30)).keys()].map(i=>i/30);
    const N=at?1:3;await Promise.all([...Array(N).keys()].map(async w=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERRO',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));
      await p.goto(url);await p.waitForFunction('window.pronto',{timeout:40000});await p.evaluate(n=>monta(n),n);
      for(let i=w;i<ts.length;i+=N){const d=await p.evaluate(t=>quadro(t,1),ts[i]);fs.writeFileSync(`${out}/${n}_${at?'t'+ts[i]:String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}}))}));
  await b.close();srv.close()});

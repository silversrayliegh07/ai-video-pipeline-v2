// Renders an animated HTML page to video, one exact frame at a time.
// video:  node render/html/render.mjs example.html 0 4 out.mp4
// stills: node render/html/render.mjs example.html 0 4 still 0.5,1.2,3
// The page needs window.ready=true and a seek(t) function. Set CHROME if Chrome isn't called google-chrome,
// and SIZE=1080x1920 for vertical video. Pages are looked up in this folder.
import {spawn} from 'child_process';import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';import {fileURLToPath} from 'url';
const [,,page,s,e,out,stills]=process.argv;const root=path.dirname(fileURLToPath(import.meta.url));const [W,H]=(process.env.SIZE||'1920x1080').split('x').map(Number);
const mt={'.html':'text/html','.js':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.png':'image/png','.otf':'font/otf'};
const srv=http.createServer((q,r)=>{const f=path.join(root,path.normalize(decodeURIComponent(q.url.split('?')[0])));if(!f.startsWith(root)){r.writeHead(403);return r.end()}fs.readFile(f,(er,d)=>{if(er){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const port=srv.address().port;
const ud=fs.mkdtempSync(path.join(os.tmpdir(),'chr-'));
const ch=spawn(process.env.CHROME||'google-chrome',['--headless=new','--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars',`--window-size=${W},${H}`,'--remote-debugging-port=0','--user-data-dir='+ud,'--disable-background-networking','--force-device-scale-factor=1','about:blank'],{stdio:['ignore','ignore','pipe']});
const ws0=await new Promise(r=>{let b='';ch.stderr.on('data',d=>{b+=d;const m=b.match(/ws:\/\/\S+/);if(m)r(m[0])})});
const tg=(await (await fetch('http://'+new URL(ws0).host+'/json')).json()).find(x=>x.type=='page');
const ws=new WebSocket(tg.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const pend={};
ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){pend[d.id](d);delete pend[d.id]}else if(d.method=='Runtime.exceptionThrown')console.error('EXC',d.params.exceptionDetails.exception?.description);else if(d.method=='Runtime.consoleAPICalled')console.error('LOG',...d.params.args.map(a=>a.value))};
const cmd=(method,params={})=>new Promise(r=>{pend[++id]=r;ws.send(JSON.stringify({id,method,params}))});
await cmd('Runtime.enable');await cmd('Page.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});
await cmd('Page.navigate',{url:`http://127.0.0.1:${port}/${page}`});
const ev=async x=>{const r=await cmd('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});if(r.result?.exceptionDetails)throw Error(JSON.stringify(r.result.exceptionDetails).slice(0,600));return r.result.result.value};
for(let i=0;i<300;i++){if(await ev('window.ready===true'))break;await new Promise(r=>setTimeout(r,200));if(i==299)throw Error('not ready')}
let lk=null,lb=null;
const grab=async t=>{const k=await ev(`seek(${t.toFixed(5)})`);if(k&&k===lk)return lb;if(typeof k=='string'&&k.startsWith('data:'))lb=Buffer.from(k.split(',')[1],'base64');else{lb=Buffer.from((await cmd('Page.captureScreenshot',{format:'jpeg',quality:93,optimizeForSpeed:true})).result.data,'base64')}lk=k&&!k.startsWith?.('data:')?k:null;return lb};
const t0=Date.now();
if(stills){for(const t of stills.split(','))fs.writeFileSync(`${out}_${t}.jpg`,await grab(+t));console.log('stills',(Date.now()-t0)/stills.split(',').length,'ms each')}
else{const n=Math.ceil(((+e)-(+s))*30-1e-6);const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','15','-r','30','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){const b=await grab(+s+i/30);if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r));if(i%60==59)console.log(i+1,'/',n,((Date.now()-t0)/(i+1)|0)+'ms/f')}
ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));console.log('DONE',out,n,'ffmpeg',code)}
ch.kill();srv.close();setTimeout(()=>{fs.rmSync(ud,{recursive:true,force:true});process.exit(0)},500);

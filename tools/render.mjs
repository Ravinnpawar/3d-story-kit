// npm run sheet            one picture every second, on one sheet: out/sheet.jpg
// npm run still -- 2.5     one frame at 2.5 seconds: out/still-2.5.jpg
// npm run video            whole video: out/video.mp4 (finished ranges are kept, so it can be resumed)
import build from './build.mjs';import fs from 'fs';import path from 'path';import {spawn,spawnSync} from 'child_process';import {createRequire} from 'module';
const [,,mode='sheet',...args]=process.argv;const req=createRequire(import.meta.url);
async function browser(){const a={args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']};let err;
 for(const m of['playwright','/opt/npm-tools/node_modules/playwright'])try{return await req(m).chromium.launch(a)}catch(e){err=e}
 console.error('No browser found. Run: npx playwright install chromium\n'+String(err.message).split('\n')[0]);process.exit(1)}
async function page(b){const p=await b.newPage();p.on('pageerror',e=>{console.error('Story error:',e.message);process.exit(1)});await p.goto('file://'+path.resolve('out/index.html'));await p.evaluate(()=>window.ready);return p}
const shot=async(p,t)=>Buffer.from(await p.evaluate(t=>window.frame(t),t),'base64');
function ff(a){const r=spawnSync('ffmpeg',['-y','-v','error',...a],{stdio:'inherit'});if(r.status!==0)throw Error('ffmpeg failed')}
const P=await build(),N=Math.round(P.seconds*30),b=await browser();
if(mode==='still'){const p=await page(b);for(const t of args){fs.writeFileSync(`out/still-${t}.jpg`,await shot(p,+t));console.log(`out/still-${t}.jpg`)}}
else if(mode==='sheet'){const p=await page(b),d='out/sheet';fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d);const step=+args[0]||Math.max(1,P.seconds/40);let n=0;for(let t=step/2;t<P.seconds;t+=step)fs.writeFileSync(`${d}/${String(n++).padStart(3,'0')}.jpg`,await shot(p,t));const c=Math.min(8,n);ff(['-i',`${d}/%03d.jpg`,'-vf',`scale=${P.width>P.height?400:240}:-1,tile=${c}x${Math.ceil(n/c)}`,'-frames:v','1','out/sheet.jpg']);console.log('out/sheet.jpg')}
else{const d='out/parts',S=150;const key=fs.readFileSync('out/index.html','utf8');if(!fs.existsSync(d+'/key')||fs.readFileSync(d+'/key','utf8')!==key){fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d,{recursive:true});fs.writeFileSync(d+'/key',key)}
 const jobs=[];for(let i=0;i<N;i+=S)jobs.push(i);const f=i=>`${d}/${String(i).padStart(6,'0')}.mp4`,todo=jobs.filter(i=>!fs.existsSync(f(i)));const T0=Date.now();let done=0;
 const work=async()=>{if(!todo.length)return;const p=await page(b);for(let i;(i=todo.shift())!==undefined;){const e=Math.min(N,i+S),o=f(i),x=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-video_track_timescale','30000',o+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
   for(let k=i;k<e;k++){const j=await shot(p,k/30);if(!x.stdin.write(j))await new Promise(r=>x.stdin.once('drain',r))}x.stdin.end();const c=await new Promise(r=>x.on('close',r));if(c)throw Error('ffmpeg failed');fs.renameSync(o+'.tmp.mp4',o);done+=e-i;console.log(`frames ${i}-${e} done, ${(done/(Date.now()-T0)*1000).toFixed(1)} per second`)}};
 await Promise.all(Array.from({length:+args[0]||2},work));
 fs.writeFileSync(d+'/list.txt',jobs.map(i=>`file '${path.basename(f(i))}'`).join('\n'));spawnSync('python3',['tools/sound.py'],{stdio:'inherit'});const a=fs.existsSync('out/sound.wav');
 ff(['-f','concat','-safe','0','-i',d+'/list.txt',...(a?['-i','out/sound.wav','-map','0:v','-map','1:a','-c:a','aac','-b:a','192k']:[]),'-c:v','copy','-movflags','+faststart','out/video.mp4']);console.log('out/video.mp4')}
await b.close();

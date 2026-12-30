import {build} from 'esbuild';import fs from 'fs';
export default async function(){const P=JSON.parse(fs.readFileSync('project.json'));
 const r=await build({entryPoints:['src/story.js'],bundle:true,minify:true,write:false,logLevel:'error'});
 const f=fs.readFileSync('node_modules/'+P.font).toString('base64');const v=fs.existsSync('voice.json')?fs.readFileSync('voice.json','utf8'):'[]',l=fs.existsSync('lines.json')?fs.readFileSync('lines.json','utf8').replace(/</g,'\\u003c'):'[]';
 fs.mkdirSync('out',{recursive:true});const js=r.outputFiles[0].text.replace(/<\/script/g,'<\\/script');
 fs.writeFileSync('out/index.html',`<meta charset=utf8><style>@font-face{font-family:Lilita;src:url(data:font/woff2;base64,${f})}</style><body><script>window.CFG={w:${P.width},h:${P.height}};window.VOICE=${v};window.LINES=${l}</script><script>${js}</script>`);return P}

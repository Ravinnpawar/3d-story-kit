import {build} from 'esbuild';import fs from 'fs';
export default async function(){const P=JSON.parse(fs.readFileSync('project.json'));
 const r=await build({entryPoints:['src/story.js'],bundle:true,minify:true,write:false,logLevel:'error'});
 const f=fs.readFileSync('node_modules/'+P.font).toString('base64');const v=fs.existsSync('voice.json')?fs.readFileSync('voice.json','utf8'):'[]',l=fs.existsSync('lines.json')?fs.readFileSync('lines.json','utf8').replace(/</g,'\\u003c'):'[]';
 // Devanagari letters (Hindi, Marathi) are not in the main font, so they come from Baloo 2 under the same name
 const dv='node_modules/@fontsource/baloo-2/files/baloo-2-devanagari-800-normal.woff2',d=fs.existsSync(dv)?`@font-face{font-family:Lilita;src:url(data:font/woff2;base64,${fs.readFileSync(dv).toString('base64')});unicode-range:U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20B9,U+25CC,U+A8E0-A8FF}`:'';
 fs.mkdirSync('out',{recursive:true});const js=r.outputFiles[0].text.replace(/<\/script/g,'<\\/script');
 fs.writeFileSync('out/index.html',`<meta charset=utf8><style>@font-face{font-family:Lilita;src:url(data:font/woff2;base64,${f})}${d}</style><body><script>window.CFG={w:${P.width},h:${P.height}};window.VOICE=${v};window.LINES=${l}</script><script>${js}</script>`);return P}

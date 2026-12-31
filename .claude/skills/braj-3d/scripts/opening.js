#!/usr/bin/env node
// How the page opens. Compare builds here before every release: this is the wait every visitor has.
//   node opening.js time  old.html new.html     time to open and memory used, each twice, in turn
//   node opening.js lines new.html              the lines of the page that take the most time while it opens
//   node opening.js same  old.html new.html     do both build exactly the same world? run it after making something faster
// Needs the same as app.js: playwright with Chromium, and three.min.js in THREE_JS or beside this file
const fs=require('fs'),path=require('path'),http=require('http'),{chromium}=require('playwright');
const [cmd,...F]=process.argv.slice(2),LIB=fs.readFileSync(process.env.THREE_JS||path.join(__dirname,'three.min.js')),HOOK='// ---------- frame\nlet last',PORT=8896;
async function visit(file,run){
 const H=fs.readFileSync(file,'utf8').replace(/https:\/\/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\/build\/three\.min\.js/g,'/three.js').replace(HOOK,()=>'window.__={scene};'+HOOK);
 const sv=http.createServer((q,r)=>{const a=q.url==='/'?['text/html',H]:q.url==='/three.js'?['text/javascript',LIB]:0;r.writeHead(a?200:404,a?{'content-type':a[0]}:{});r.end(a?a[1]:'')}).listen(PORT);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await(await b.newContext({viewport:{width:390,height:780},serviceWorkers:'block'})).newPage();
 const open=async()=>{const t=Date.now();await p.goto(`http://localhost:${PORT}/`);await p.waitForFunction(()=>window.__&&!document.getElementById('load'),null,{timeout:55000});return Date.now()-t};
 try{return await run(p,open,H)}finally{await b.close();sv.close()}}
const DO={
 async time(){for(let k=0;k<2;k++)for(const f of F)console.log(path.basename(f),await visit(f,async(p,open)=>{const t=await open(),m=await p.evaluate(()=>performance.memory.usedJSHeapSize/1e6|0);return(t/1e3).toFixed(1)+' s, '+m+' MB'}))},
 async lines(){for(const f of F)await visit(f,async(p,open,H)=>{const c=await p.context().newCDPSession(p);await c.send('Profiler.enable');await c.send('Profiler.setSamplingInterval',{interval:2000});await c.send('Profiler.start');await open();const{profile:P}=await c.send('Profiler.stop'),T={},L=H.split('\n');
  for(const n of P.nodes)if(n.callFrame.url.endsWith(PORT+'/'))for(const k of n.positionTicks||[])T[k.line]=(T[k.line]||0)+k.ticks*2;
  for(const[k,v]of Object.entries(T).sort((a,b)=>b[1]-a[1]).slice(0,16))console.log(String(v).padStart(6)+' ms  line '+k+': '+L[k-1].trim().slice(0,130))})},
 async same(){const o=[];for(const f of F){const h=await visit(f,async(p,open)=>{await open();return p.evaluate(()=>{let g=0,n=0;const add=a=>{const u=new Uint32Array(a.buffer,a.byteOffset,a.byteLength>>2);for(let i=0;i<u.length;i++)g=(Math.imul(g,31)+u[i])|0;n+=u.length},seen=new Set();window.__.scene.traverse(m=>{if(!m.isMesh)return;if(m.isInstancedMesh)add(m.instanceMatrix.array.slice(0,m.count*16));add(new Float32Array(m.position.toArray()));const q=m.geometry;if(seen.has(q))return;seen.add(q);for(const k of['position','normal','color']){const a=q.attributes[k];if(a&&a.array instanceof Float32Array)add(a.array)}});return g+' over '+n+' numbers'})});console.log(path.basename(f),h);o.push(h)}console.log(o.every(h=>h===o[0])?'the same world':'NOT the same')}};
(async()=>{if(!DO[cmd]||!F.length){console.log(fs.readFileSync(__filename,'utf8').split('\n').slice(1,7).join('\n'));process.exit(2)}await DO[cmd]()})().catch(e=>{console.log('FAIL',e.message.slice(0,300));process.exit(1)});

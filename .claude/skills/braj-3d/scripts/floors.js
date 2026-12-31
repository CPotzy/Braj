#!/usr/bin/env node
// Measures where people can stand (stairs, terraces, platforms) from the finished model, for one town, and stores it in the page.
//   node floors.js bar                    measures and says how it compares with what the page holds now
//   node floors.js bar --write            also puts the new heights into index.html (then set BUILD and version.json)
// Run it after moving or reshaping anything people walk on: gov = Govardhan, bar = Barsana, vri = Vrindavan. About 30 s.
// Options: --page file.html  --port 8890.  Needs the same as app.js.
const fs=require('fs'),path=require('path'),http=require('http'),{chromium}=require('playwright');
const A=process.argv.slice(2),opt=(n,d)=>{const i=A.indexOf('--'+n);return i<0?d:A.splice(i,2)[1]};
const PAGE=opt('page',path.join(__dirname,'../../../../index.html')),PORT=+opt('port',8890),WRITE=A.includes('--write'),REG=A[0],N={gov:0,bar:1,vri:2}[REG];
if(N===undefined){console.log(fs.readFileSync(__filename,'utf8').split('\n').slice(1,6).join('\n'));process.exit(2)}
const LIB=process.env.THREE_JS||path.join(__dirname,'three.min.js'),HOOK='// ---------- frame\nlet last';
const one=(s,a,b)=>{if(s.split(a).length!==2)throw Error('expected exactly once: '+a.slice(0,60));return s.replace(a,()=>b)};
const src=fs.readFileSync(PAGE,'utf8'),M=src.match(/for\(const s of(\['[\w-]*', ?'[\w-]*', ?'[\w-]*'\])\)\{let i=0,z=0,x=0;/);if(!M)throw Error('the stored floors were not found');
const L=M[1].slice(2,-2).split(/', ?'/),had=L[N];
// measured from a page that holds no heights for this town: the stored ones would be taken for the ground
const blank=L.slice();blank[N]='';let H=one(src,M[1],"['"+blank.join("','")+"']");
H=one(H,'cutUp(scene);','');H=one(H,'HKIT.step();','');            // whole meshes, and no window ledges
H=H.replace(/https:\/\/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\/build\/three\.min\.js/g,'/three.js');
H=one(H,HOOK,"window.__={THREE,scene,gyAt,inH,wet,block,goReg:goReg,step:d=>step(d),noFly:()=>{fly=null}};window.GVstop=1;"+HOOK);
const measure=REG=>{const G=window.__;G.goReg(REG);G.noFly();G.step(.001);
const T3=G.THREE,reg=REG,CS=.5,OX=100003;const RB={gov:[-560,1300,-1400,760],bar:[-1500,-560,-2400,-1400],vri:[1300,3150,-2400,760]}[reg],LO=reg==='bar'?.1:.13,HI=1.15;
// heights in Barsana are kept as the difference from the ground, elsewhere as they are
const base=new Map(),cells=new Map();const bs=(a,b)=>{if(reg!=='bar')return 0;const k=a*OX+b;let v=base.get(k);if(v===undefined){v=G.gyAt(a*CS,b*CS);base.set(k,v)}return v};
const A=new T3.Vector3,B=new T3.Vector3,C2=new T3.Vector3,M=new T3.Matrix4;let nt=0;
// every nearly level triangle marks the half-unit squares it covers with its height
const tri=()=>{const ux=B.x-A.x,uy=B.y-A.y,uz=B.z-A.z,vx=C2.x-A.x,vy=C2.y-A.y,vz=C2.z-A.z,nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;if(ny<=0||ny*ny<.97*(nx*nx+ny*ny+nz*nz))return;const ym=Math.max(A.y,B.y,C2.y);if(reg!=='bar'&&(ym<LO||Math.min(A.y,B.y,C2.y)>1.7))return;const x0=Math.ceil(Math.max(RB[0],Math.min(A.x,B.x,C2.x))/CS),x1=Math.floor(Math.min(RB[1],Math.max(A.x,B.x,C2.x))/CS),z0=Math.ceil(Math.max(RB[2],Math.min(A.z,B.z,C2.z))/CS),z1=Math.floor(Math.min(RB[3],Math.max(A.z,B.z,C2.z))/CS);if(x1<x0||z1<z0)return;if((x1-x0)*(z1-z0)>3e5){big.push([x1-x0,z1-z0,+ym.toFixed(2)]);return}nt++;const D=(B.z-C2.z)*(A.x-C2.x)+(C2.x-B.x)*(A.z-C2.z);if(!D)return;for(let a=x0;a<=x1;a++)for(let b=z0;b<=z1;b++){const X=a*CS,Z=b*CS,u=((B.z-C2.z)*(X-C2.x)+(C2.x-B.x)*(Z-C2.z))/D,v=((C2.z-A.z)*(X-C2.x)+(A.x-C2.x)*(Z-C2.z))/D;if(u<-1e-6||v<-1e-6||u+v>1.000001)continue;const y=u*A.y+v*B.y+(1-u-v)*C2.y-bs(a,b);if(y<LO||y>(reg==='vri'&&Math.abs(X-1775)<34&&Math.abs(Z+850)<36?1.7:HI))continue;const k=a*OX+b,c=cells.get(k);if(c===undefined||y>c)cells.set(k,y)}};const big=[];
const walk=o=>{if(!o.visible||o.userData.kb||o.userData.mv)return;if(o.isMesh&&o.geometry.attributes.position&&!o.isSkinnedMesh&&!(o.material.transparent&&o.material.opacity<.6)&&!(o.material.alphaTest>0)){const g=o.geometry,P=g.attributes.position,I=g.index,n=(I?I.count:P.count)/3,ic=o.isInstancedMesh?o.count:1,pa=P.array,sz=P.itemSize,ia=I&&I.array;o.updateWorldMatrix(true,false);if(!g.boundingBox)g.computeBoundingBox();const bb=g.boundingBox,W=Math.max(bb.max.x-bb.min.x,bb.max.z-bb.min.z);const mv=(v,j)=>v.set(pa[j*sz],pa[j*sz+1],pa[j*sz+2]).applyMatrix4(M);if(!o.isInstancedMesh||W>.6&&n<5000)for(let k=0;k<ic;k++){if(o.isInstancedMesh){o.getMatrixAt(k,M);M.premultiply(o.matrixWorld)}else M.copy(o.matrixWorld);for(let i=0;i<n*3;i+=3){mv(A,ia?ia[i]:i);mv(B,ia?ia[i+1]:i+1);mv(C2,ia?ia[i+2]:i+2);tri()}}}for(const c of o.children)walk(c)};
walk(G.scene);
// opening: a cell stays only inside a square of 1 by 1 with nothing rising more than .5 in it
const ok=new Set();for(const[k,y]of cells){for(const[dx,dz]of[[0,0],[-1,0],[0,-1],[-1,-1]]){const q=[k+dx*OX+dz,k+(dx+1)*OX+dz,k+dx*OX+dz+1,k+(dx+1)*OX+dz+1].map(e=>cells.get(e));if(q.every(v=>v!==undefined&&Math.abs(v-y)<.5)){ok.add(k);break}}}
// pieces: small ones are furniture
const seen=new Set(),keep=[];let pieces=0;for(const k of ok){if(seen.has(k))continue;const st=[k],m=[];seen.add(k);while(st.length){const c=st.pop();m.push(c);for(const d of[OX,-OX,1,-1]){const e=c+d;if(ok.has(e)&&!seen.has(e)&&Math.abs(cells.get(e)-cells.get(c))<.6){seen.add(e);st.push(e)}}}const mx=Math.max(...m.slice(0,5000).map(c=>cells.get(c)));if(m.length>=(mx>.5?14:6)){pieces++;for(const c of m)keep.push(c)}}
const out=[];for(const k of keep){const b0=Math.round(k/OX),b=k-b0*OX,X=b0*CS,Z=b*CS;if(G.inH(X,Z,.02)||G.wet(X,Z,.05))continue;const q=G.block(X,Z);if(Math.hypot(q[0]-X,q[1]-Z)>.3)continue;out.push([b0,b,Math.round(cells.get(k)*50)])}
out.sort((p,q)=>p[1]-q[1]||p[0]-q[0]);const E=[];let pz=0,pe=0,runs=0;const v=n=>{n=n<0?-2*n-1:2*n;let t='';do{let d=n&31;n>>=5;if(n)d|=32;t+='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'[d]}while(n);E.push(t)};for(let i=0;i<out.length;){let j=i;while(j+1<out.length&&out[j+1][1]===out[i][1]&&out[j+1][0]===out[j][0]+1&&Math.abs(out[j+1][2]-out[i][2])<2)j++;v(out[i][1]-pz);v(out[i][0]-pe);v(j-i);v(out[i][2]);pz=out[i][1];pe=out[j][0];runs++;i=j+1}return{cells:out.length,runs,data:E.join('')}};
(async()=>{const lib=fs.readFileSync(LIB),sv=http.createServer((q,r)=>{const u=q.url.split('?')[0],a=u==='/'?['text/html',H]:u==='/three.js'?['text/javascript',lib]:0;r.writeHead(a?200:404,a?{'content-type':a[0]}:{});r.end(a?a[1]:'')}).listen(PORT);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await(await b.newContext({viewport:{width:200,height:150},serviceWorkers:'block'})).newPage();p.on('pageerror',e=>{console.log('FAIL error in the app:',e.message.slice(0,200));process.exitCode=1});
 await p.addInitScript(()=>localStorage.setItem('gov-seen','99'));await p.goto(`http://localhost:${PORT}/`);await p.waitForFunction(()=>window.__&&!document.getElementById('load'),null,{timeout:45000});
 const r=await p.evaluate(measure,REG);await b.close();sv.close();
 console.log(`${REG}: ${r.cells} squares in ${r.runs} rows, ${r.data.length} characters; the page held ${had.length}${r.data===had?' and they are the same':''}`);
 if(had.length&&r.data.length<had.length*.6)console.log('WARNING much less than before: something hid the floors, look before writing');
 if(WRITE){L[N]=r.data;fs.writeFileSync(PAGE,one(src,M[1],"['"+L.join("','")+"']"));console.log('wrote',PAGE)}})().catch(e=>{console.log('FAIL',e.message.slice(0,400));process.exit(1)});

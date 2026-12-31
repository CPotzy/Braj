// Keeps the page, the 3D library and the letters on the phone, so Braj opens without a connection.
// The page itself is always fetched fresh when there is one. Recordings are never stored.
const C='braj-1',LIB='https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js';
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(async c=>{await c.addAll(['./','manifest.webmanifest','icons/icon-192.png']);await c.add(new Request(LIB,{mode:'cors'})).catch(()=>{})}).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('braj-')&&n!==C).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.pathname.includes('/audio/')||u.pathname.endsWith('/version.json')||u.searchParams.has('v')||r.headers.has('range'))return;
 if(r.mode==='navigate'){if(!u.href.startsWith(self.registration.scope))return;e.respondWith((async()=>{const c=await caches.open(C),old=await c.match('./');const net=fetch(r,{cache:'no-cache'}).then(n=>{if(n.ok)e.waitUntil(c.put('./',n.clone()));return n});if(!old)return net;
  let t;const late=new Promise(f=>t=setTimeout(()=>f(old),6000));try{return await Promise.race([net,late])}catch(x){return old}finally{clearTimeout(t);net.catch(()=>{})}})());return}
 const keep=u.href===LIB||u.host==='fonts.googleapis.com'||u.host==='fonts.gstatic.com'||u.origin===self.location.origin;if(!keep)return;
 e.respondWith(caches.open(C).then(async c=>{const h=await c.match(r);if(h&&u.href===LIB)return h;const net=fetch(r).then(n=>{if(n.ok||n.type==='opaque')e.waitUntil(c.put(r,n.clone()));return n});if(h){net.catch(()=>{});return h}return net}))});

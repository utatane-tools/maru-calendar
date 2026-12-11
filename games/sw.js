const C='games-v19-memoria-art';
const BASE=['./','./index.html','./memoria.html','./manifest.json','./icon.svg','../queens/','../queens/index.html','../queens/sw.js','../queens/manifest.json','../queens/icon.svg'];
const ART=['./art/credits.json',...Array.from({length:198},(_,i)=>'./art/'+(1+Math.floor(i/18))+'-'+(i%18)+'.webp')];
self.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(C);try{await c.addAll(BASE);for(let i=0;i<ART.length;i+=12){await c.addAll(ART.slice(i,i+12))}const credits=await (await c.match('./art/credits.json')).json();if(credits.length!==198)throw Error('Incomplete artwork');await self.skipWaiting()}catch(err){await caches.delete(C);throw err}})()));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith((async()=>{const c=await caches.open(C),r=await c.match(e.request);if(r)return r;return fetch(e.request)})())});
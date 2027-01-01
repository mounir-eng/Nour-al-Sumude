const CORE='samed-core-v32',UNITS='samed-units-v27';
const ASSETS=['./','./index.html','./app.js','./styles.css','./dashboard-v13.css','./manifest.webmanifest','./icon-192.png','./icon-512.png','./offline.html','./contact.html','./curriculum.html','./tools.js','./curriculum/catalog.json','./unit.js','./review.js','./foundation.js','./review.css'];
const UNIT1='./curriculum/3_as/streams/scientific/physics/chapters/ch01_quantite_mouvement/';
const UNIT1_NEW=['physics-hub.html','physics-activities.html',...[1,2,3,4,5,6].map(n=>`activity-momentum-${n}.html`)].map(f=>UNIT1+f);
const fresh=list=>list.map(url=>new Request(url,{cache:'reload'}));
// من حمّل الوحدة الأولى سابقًا تُحدَّث نسخته المخزنة، وتُضاف إليها التجارب
const refreshUnit1=()=>caches.open(UNITS).then(async cache=>{if(await cache.match(UNIT1+'physics-hub.html'))await cache.addAll(fresh(UNIT1_NEW))});
self.addEventListener('install',event=>event.waitUntil(caches.open(CORE).then(cache=>cache.addAll(fresh(ASSETS))).then(refreshUnit1).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CORE&&!key.startsWith('samed-units-')).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{if(event.request.method!=='GET')return;event.respondWith(caches.open(CORE).then(core=>core.match(event.request)).then(fresh=>fresh||caches.match(event.request)).then(hit=>hit||fetch(event.request).then(response=>{const copy=response.clone();caches.open(CORE).then(cache=>cache.put(event.request,copy));return response}).catch(()=>caches.match('./offline.html'))))});

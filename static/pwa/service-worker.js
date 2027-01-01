const CORE='samed-core-v39',UNITS='samed-units-v27';
const ASSETS=['./solve.js','./solve.css','./fonts.css','./fonts/tajawal-arabic-400-normal.woff2','./fonts/tajawal-latin-400-normal.woff2','./fonts/tajawal-arabic-500-normal.woff2','./fonts/tajawal-latin-500-normal.woff2','./fonts/tajawal-arabic-700-normal.woff2','./fonts/tajawal-latin-700-normal.woff2','./fonts/tajawal-arabic-800-normal.woff2','./fonts/tajawal-latin-800-normal.woff2','./fonts/cairo-arabic-700-normal.woff2','./fonts/cairo-latin-700-normal.woff2','./fonts/cairo-arabic-800-normal.woff2','./fonts/cairo-latin-800-normal.woff2','./','./index.html','./app.js','./styles.css','./dashboard-v13.css','./manifest.webmanifest','./icon-192.png','./icon-512.png','./offline.html','./contact.html','./curriculum.html','./tools.js','./curriculum/catalog.json','./unit.js','./review.js','./foundation.js','./review.css'];
const UNIT1='./curriculum/3_as/streams/scientific/physics/chapters/ch01_quantite_mouvement/';
const UNIT1_NEW=['physics-hub.html','physics-activities.html','physics-foundation.html','physics-review.html','physics-textbook.html','unit.html','activity-momentum-1.html','activity-momentum-2.html','activity-momentum-3.html','activity-momentum-4.html','activity-momentum-5.html','activity-momentum-6.html','unit-physics-textbook-data.js','unit-momentum-data.js','unit-physics-review-data.js','unit-physics-foundation-data.js'].map(f=>UNIT1+f);
const UNIT2='./curriculum/3_as/streams/scientific/physics/chapters/ch02_courant_electrique/';
const UNIT2_NEW=['physics-hub.html','physics-foundation.html','physics-review.html','physics-textbook.html','unit.html','electric-lab.html','unit-physics-textbook-data.js','unit-electric-data.js','unit-physics-review-data.js','unit-physics-foundation-data.js'].map(f=>UNIT2+f);
const UNIT3='./curriculum/3_as/streams/scientific/chemistry/chapters/ch01_structure_electronique/';
const UNIT3_NEW=['chemistry-hub.html','chemistry-foundation.html','chemistry-review.html','chemistry-textbook.html','chemistry-unit.html','chemistry-lab.html','unit-chemistry-textbook-data.js','unit-chemistry-data.js','unit-chemistry-review-data.js','unit-chemistry-foundation-data.js'].map(f=>UNIT3+f);
const UNIT4='./curriculum/3_as/streams/scientific/chemistry/chapters/ch02_acides_bases/';
const UNIT4_NEW=['chemistry-hub.html','chemistry-foundation.html','chemistry-review.html','chemistry-textbook.html','chemistry-unit.html','chemistry-lab.html','unit-chemistry-textbook-data.js','unit-chemistry-data.js','unit-chemistry-review-data.js','unit-chemistry-foundation-data.js'].map(f=>UNIT4+f);
const fresh=list=>list.map(url=>new Request(url,{cache:'reload'}));
// من حمّل وحدة سابقًا تُحدَّث نسخته المخزنة في كل مخازن الوحدات، القديمة أيضًا
const refreshUnits=()=>caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('samed-units-')).map(async key=>{
 const cache=await caches.open(key);
 for(const [dir,files,hub] of [[UNIT1,UNIT1_NEW,'physics-hub.html'],[UNIT2,UNIT2_NEW,'physics-hub.html'],[UNIT3,UNIT3_NEW,'chemistry-hub.html'],[UNIT4,UNIT4_NEW,'chemistry-hub.html']]){
  if(key===UNITS&&await cache.match(dir+hub)){await cache.addAll(fresh(files));continue}
  for(const url of files)if(await cache.match(url))await cache.add(new Request(url,{cache:'reload'})).catch(()=>{});
 }
})));
self.addEventListener('install',event=>event.waitUntil(caches.open(CORE).then(cache=>cache.addAll(fresh(ASSETS))).then(refreshUnits).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CORE&&!key.startsWith('samed-units-')).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
const cached=request=>caches.open(CORE).then(core=>core.match(request)).then(hit=>hit||caches.match(request));
// نحفظ النسخة الجديدة أينما كانت النسخة القديمة
async function store(request,response){
 const keys=(await caches.keys()).filter(k=>k.startsWith('samed-units-'));
 await (await caches.open(CORE)).put(request,response.clone());
 for(const key of keys){const cache=await caches.open(key);if(await cache.match(request))await cache.put(request,response.clone())}
}
// الصفحات والبرامج والبيانات: من الشبكة أولًا، ومن المخزن عند انقطاعها أو بطئها
function networkFirst(event){
 const request=event.request;
 const net=fetch(request.url,{cache:'no-cache',credentials:'same-origin'}).then(async response=>{
  if(response.redirected&&request.mode==='navigate')return Response.redirect(response.url);
  if(!response.ok)return (await cached(request))||response;
  await store(request,response.clone()).catch(()=>{});
  return response;
 });
 event.waitUntil(net.catch(()=>{}));
 const slow=new Promise(resolve=>setTimeout(resolve,4000)).then(()=>cached(request)).then(hit=>hit||net);
 return Promise.race([net,slow]).catch(()=>cached(request)).then(response=>response||caches.match('./offline.html'));
}
self.addEventListener('fetch',event=>{
 if(event.request.method!=='GET')return;
 const url=new URL(event.request.url);
 if(url.origin===location.origin&&(event.request.mode==='navigate'||/\.(html|js|css|json|webmanifest)$/.test(url.pathname))){event.respondWith(networkFirst(event));return}
 event.respondWith(cached(event.request).then(hit=>hit||fetch(event.request).then(response=>{const copy=response.clone();caches.open(CORE).then(cache=>cache.put(event.request,copy));return response}).catch(()=>caches.match('./offline.html'))));
});

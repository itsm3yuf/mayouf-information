// Mayouf Information service worker.
// Network first: when the phone is online every file comes fresh from the site, so an update
// published once reaches everyone on their next open. The cache is only the offline copy.
const CACHE = "mayouf-2.6.1";
const SHELL = ["./","index.html","data/en1.js","data/en2.js","data/en3.js","data/en4.js","data/ar.js","voice-text.js","data/img.js","hero.jpg","manifest.webmanifest","icon-192.png","icon-512.png","apple-touch-icon.png"];
self.addEventListener("install", e=>{
  e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:"reload"})))).then(()=>self.skipWaiting()));
});
self.addEventListener("activate", e=>{
  e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});
self.addEventListener("fetch", e=>{
  const req = e.request;
  if(req.method !== "GET") return;
  // Voice clips go straight to the network: media needs byte-range answers, which this cache does not give
  if(/\/voice\//.test(req.url)) return;
  // The version check must always see the live site, never a cached answer
  if(/\/version\.json/.test(req.url)) return;
  const same = new URL(req.url).origin === location.origin;
  e.respondWith((async ()=>{
    const cache = await caches.open(CACHE);
    try{
      const res = await fetch(same ? new Request(req.url,{cache:"no-cache"}) : req);
      if(res && (res.status === 200 || res.type === "opaque")) cache.put(req, res.clone());
      return res;
    }catch(err){
      const hit = await cache.match(req, {ignoreSearch:true}) || (req.mode === "navigate" ? await cache.match("index.html") : null);
      if(hit) return hit;
      throw err;
    }
  })());
});

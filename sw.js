/* Safety Circuit Trainer: offline cache. Source: src/sw.js. build.py fills in the cache name (a hash of
   the site's contents) and the core file list, and writes sw.js next to index.html. */
const CACHE = "sct-815880fee8eb";
const CORE = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "print/400a/sheet05.png", "print/400a/sheet07.png", "print/400a/sheet08.png", "print/400a/sheet15.png", "print/3300/sheet08.png", "print/3300/sheet13.png", "print/3300/sheet15.png", "print/330a/sheet05.png", "print/330a/sheet07.png", "print/330a/sheet08.png", "print/mph2/sheet04.png", "print/mph2/sheet06.png", "print/mph2/sheet08.png"];

// install: cache the app and the sheets every exercise uses
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

// activate: drop the caches of older builds
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("sct-") && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// fetch: cache first. Anything else from this site (other sheets) is cached the first time it is opened.
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(req, { ignoreSearch: true }) || (req.mode === "navigate" ? await c.match("./") : null);
    if (hit) return hit;
    const res = await fetch(req);
    if (res.ok && res.type === "basic") c.put(req, res.clone());
    return res;
  }));
});

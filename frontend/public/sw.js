const CACHE_NAME = "baristapp-shell-v4";
const SHELL_ASSETS = [
  "/",
  "/index.html",
  "/offline.html",
  "/icons/icon.svg",
  "/icons/icon-192.png",
  "/icons/icon-512.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then(async (cache) => {
        await cache.addAll(SHELL_ASSETS);
        // The first page may load before this worker controls it. Cache Vite entry assets too.
        const html = await (await cache.match("/index.html")).text();
        const assets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"]+\.(?:js|css))"/g)];
        await cache.addAll([...new Set(assets.map((match) => match[1]))]);
      })
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((k) => k.startsWith("baristapp-shell-") && k !== CACHE_NAME).map((k) => caches.delete(k)))
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // Never cache API requests, authenticated uploads, or non-GET methods (security rule)
  if (request.method !== "GET" || url.pathname.startsWith("/api/")) {
    return;
  }

  // Navigation requests: network-first (refreshing cached /index.html), fall back to app shell or offline page
  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request, { cache: "no-cache" })
        .then((res) => {
          const ct = res.headers.get("content-type") || "";
          if (res && res.status === 200 && res.type === "basic" && ct.includes("text/html")) {
            const copy = res.clone();
            event.waitUntil(
              caches.open(CACHE_NAME).then((cache) => cache.put("/index.html", copy))
            );
          }
          return res;
        })
        .catch(async () => {
          const cachedApp = await caches.match("/index.html");
          if (cachedApp) return cachedApp;
          const offlinePage = await caches.match("/offline.html");
          return offlinePage || new Response("Offline", { status: 503 });
        })
    );
    return;
  }

  // Never cache sw.js or manifest in the runtime cache
  if (url.pathname === "/sw.js" || url.pathname === "/manifest.webmanifest") {
    return;
  }

  // Static same-origin assets: cache-first for fingerprinted /assets/*, network-first otherwise
  if (url.origin === self.location.origin) {
    const isHashedAsset = url.pathname.startsWith("/assets/");
    event.respondWith(
      caches.match(request).then((cached) => {
        if (cached && isHashedAsset) return cached;
        const networkFetch = fetch(request)
          .then((res) => {
            const ct = res.headers.get("content-type") || "";
            const isUnexpectedHtml = isHashedAsset && ct.includes("text/html");
            if (res && res.status === 200 && res.type === "basic" && !isUnexpectedHtml) {
              const copy = res.clone();
              caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
            }
            return res;
          })
          .catch(() => cached || new Response("Offline", { status: 503 }));

        if (cached) {
          if (!isHashedAsset) {
            event.waitUntil(networkFetch);
          }
          return cached;
        }
        return networkFetch;
      })
    );
  }
});

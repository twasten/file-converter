/* Service worker: lets the converter install as an app and run without internet.
 *
 * - The app shell (page, interface, worker, icons) is saved when the app is installed.
 * - Converters (e/*.js) and their heavy parts (a/**, about 50 MB in all) are saved the first
 *   time a conversion needs them, so a phone does not download everything at once.
 * - Files in a/ carry a content hash in their name, so a saved copy never goes stale.
 * - Everything else is served from the saved copy and refreshed in the background.
 *
 * After changing any file, raise VERSION so installed apps pick up the change.
 */
const VERSION = "v2";
const SHELL = `shell-${VERSION}`;
const RUNTIME = `runtime-${VERSION}`;
const ASSETS = "assets"; // hashed files: kept across versions

const SHELL_FILES = [
  "./", "index.html", "ui.js", "core.js", "worker.js", "manifest.webmanifest",
  "icons/icon.svg", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png",
  // the "Try an example" files (about 330 KB); the first one opens on its own at start
  "s/operations-report.md", "s/service-agreement.pdf", "s/sales-pipeline.csv", "s/lobby-mural.jpg",
  "s/wayfinding-mark.svg", "s/screen-recording.mp4", "s/voice-memo.mp3", "s/mounting-bracket.step.txt",
  "s/finance-team.ics.txt", "s/site-visit-route.gpx.xml",
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(SHELL).then((c) => c.addAll(SHELL_FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  const keep = new Set([SHELL, RUNTIME, ASSETS]);
  event.waitUntil(
    caches.keys()
      .then((names) => Promise.all(names.filter((n) => !keep.has(n)).map((n) => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET" || req.headers.has("range")) return;
  const url = new URL(req.url);
  const scope = new URL(self.registration.scope);

  if (url.origin === scope.origin && url.pathname.startsWith(scope.pathname + "a/")) {
    event.respondWith(cacheFirst(req, ASSETS));
  } else if (url.origin === scope.origin) {
    event.respondWith(staleWhileRevalidate(req, req.mode === "navigate" ? SHELL : RUNTIME, event));
  } else if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") {
    event.respondWith(staleWhileRevalidate(req, RUNTIME, event));
  }
});

async function cacheFirst(req, cacheName) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok) await cache.put(req, res.clone());
  return res;
}

async function staleWhileRevalidate(req, cacheName, event) {
  const cache = await caches.open(cacheName);
  const hit = (await cache.match(req, { ignoreSearch: req.mode === "navigate" }))
    || (await caches.match(req, { ignoreSearch: req.mode === "navigate" }));
  const update = fetch(req)
    .then((res) => { if (res.ok || res.type === "opaque") cache.put(req, res.clone()); return res; })
    .catch(() => null);
  if (hit) {
    event.waitUntil(update);
    return hit;
  }
  const res = await update;
  if (res) return res;
  if (req.mode === "navigate") {
    const page = await caches.match("index.html");
    if (page) return page;
  }
  return new Response("Offline, and this part of the app has not been saved yet.", {
    status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}

/* Service worker of the installable app. Source: tools/app/sw.js, copied to docs/sw.js by tools/build.py.
 *
 * - Pages, CSS, JS, PDF: always the network first, so a correction is visible at once; the saved copy is used
 *   only when the phone is offline or the network takes more than SLOW milliseconds.
 * - Sound clips (the file name is a hash of the sentence): saved copy first, so a clip is downloaded once.
 * - Only this site's own files: Supabase, YouTube and Google Fonts are never touched. Nothing is sent anywhere.
 *
 * To withdraw the app one day, do not delete this file (phones would keep the old one): replace its content by
 *   self.addEventListener("install",()=>self.skipWaiting());
 *   self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith("jgle-")).map(n=>caches.delete(n)))).then(()=>self.registration.unregister())));
 */
"use strict";
const CORE = "jgle-core-1", PAGES = "jgle-pages-1", AUDIO = "jgle-audio-1";
const LIMIT = { [PAGES]: 150, [AUDIO]: 1500 };
const SLOW = 5000;
const FILES = ["offline/", "en/offline/", "manifest.webmanifest", "assets/js/site.js", "assets/js/account.js",
  "assets/css/tokens.css", "assets/css/main.css", "assets/css/premium.css", "assets/css/palette.css", "assets/css/jg.css",
  "assets/img/logo-light-96.png", "assets/img/logo-dark-96.png"];
const ROOT = new URL("./", self.location).href;

/* One saved copy per page: "…/index.html", "?app=1" and "?lesson=…" are the same file. */
const keyOf = url => { const u = new URL(url); return u.origin + u.pathname.replace(/index\.html$/, ""); };
const cacheOf = path => /\.mp3$/.test(path) ? AUDIO : /\.(css|js|png|ico|webmanifest)$/.test(path) ? CORE : PAGES;

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CORE)
    .then(c => Promise.all(FILES.map(f => fetch(ROOT + f, { cache: "no-cache" }).then(r => { if (!r.ok) throw new Error(f); return c.put(ROOT + f, r); }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", event => {
  event.waitUntil(caches.keys()
    .then(names => Promise.all(names.filter(n => n.startsWith("jgle-") && ![CORE, PAGES, AUDIO].includes(n)).map(n => caches.delete(n))))
    .then(() => self.clients.claim()));
});

/* Saves a good answer, newest last, and forgets the oldest ones above the limit. A full phone is not an error. */
async function save(name, key, response) {
  try {
    const c = await caches.open(name);
    if (LIMIT[name]) await c.delete(key);
    await c.put(key, response);
    if (LIMIT[name]) { const keys = await c.keys(); await Promise.all(keys.slice(0, Math.max(0, keys.length - LIMIT[name])).map(k => c.delete(k))); }
  } catch (e) { /* storage full or refused: the site simply works as before */ }
}

async function networkFirst(event, name, key) {
  const saved = await caches.match(key);
  const live = fetch(event.request).then(r => {
    if (r.status === 200 && r.type === "basic" && !r.redirected) { const copy = r.clone(); event.waitUntil(save(name, key, copy)); }
    return r;
  });
  event.waitUntil(live.catch(() => {}));
  if (saved) {
    const slow = new Promise(done => setTimeout(done, SLOW, saved));
    return Promise.race([live.catch(() => saved), slow]);
  }
  try { return await live; } catch (e) {
    if (event.request.mode !== "navigate") throw e;
    const wanted = event.request.url; // a redirect, so that the relative links of the offline page stay right
    return Response.redirect(ROOT + (wanted.startsWith(ROOT + "en/") ? "en/" : "") + "offline/?from=" + encodeURIComponent(wanted.slice(ROOT.length)), 302);
  }
}

/* Audio players ask for a part of the file ("Range"); Safari refuses anything but a 206 answer. */
async function audio(event, key) {
  let full = await caches.match(key);
  if (!full) {
    full = await fetch(key);
    if (full.status !== 200) return full;
    event.waitUntil(save(AUDIO, key, full.clone()));
  }
  const range = /^bytes=(\d*)-(\d*)$/.exec(event.request.headers.get("range") || "");
  if (!range || (!range[1] && !range[2])) return full;
  const data = await full.arrayBuffer(), size = data.byteLength;
  const start = range[1] ? Number(range[1]) : Math.max(0, size - Number(range[2]));
  const end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
  if (start >= size || start > end) return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
  return new Response(data.slice(start, end + 1), { status: 206, statusText: "Partial Content", headers: {
    "Content-Type": "audio/mpeg", "Accept-Ranges": "bytes", "Content-Length": String(end - start + 1), "Content-Range": `bytes ${start}-${end}/${size}` } });
}

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET" || !req.url.startsWith(ROOT)) return;
  const key = keyOf(req.url), name = cacheOf(key);
  event.respondWith(name === AUDIO ? audio(event, key) : networkFirst(event, name, key));
});

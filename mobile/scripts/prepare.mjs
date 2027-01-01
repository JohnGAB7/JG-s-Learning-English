/* docs/ (the built site) -> mobile/www (the files delivered inside the app). Run tools/build.py first.
   Inside: every lesson, Speak, Studios, review, My space, and the sounds of level A1. Left on the website: news, PDF sheets, the other sounds. */
import { build } from "esbuild";
import fs from "node:fs";
import path from "node:path";

const HERE = path.resolve(import.meta.dirname, ".."), DOCS = path.resolve(HERE, "../docs"), WWW = path.join(HERE, "www");
const SITE = "https://jg-s-learning-english.pages.dev/";
const LEFT = /^(docs|news|en\/news|fiches|en\/fiches|app|en\/app|offline|en\/offline|assets\/audio)(\/|$)|^(sw\.js|manifest\.webmanifest|README\.md|architecture-pedagogique\.md|\.nojekyll)$/;
const posix = p => p.split(path.sep).join("/");

fs.rmSync(WWW, { recursive: true, force: true });
fs.cpSync(DOCS, WWW, { recursive: true, filter: src => !LEFT.test(posix(path.relative(DOCS, src))) });
const files = dir => fs.readdirSync(dir, { withFileTypes: true }).flatMap(d => d.isDirectory() ? files(path.join(dir, d.name)) : [path.join(dir, d.name)]);
const pages = files(WWW).filter(f => f.endsWith(".html"));

const clips = new Set();
for (const f of pages) if (/lessons\/a1-\d+\/index\.html$/.test(posix(f)))
  for (const m of fs.readFileSync(f, "utf8").matchAll(/data-speak-clips="([^"]+)"/g)) m[1].split(" ").forEach(id => clips.add(id));
fs.mkdirSync(path.join(WWW, "assets/audio"), { recursive: true });
for (const id of clips) fs.copyFileSync(path.join(DOCS, "assets/audio", id + ".mp3"), path.join(WWW, "assets/audio", id + ".mp3"));

await build({ entryPoints: [path.join(HERE, "src/native.js")], outfile: path.join(WWW, "assets/js/native.js"), bundle: true, minify: true, format: "iife", target: "es2020",
  define: { __CLIPS__: JSON.stringify([...clips]) } });
fs.copyFileSync(path.join(HERE, "src/native.css"), path.join(WWW, "assets/css/native.css"));

/* Fonts and the sign-in library are delivered with the app instead of being fetched from Google and jsDelivr. */
fs.mkdirSync(path.join(WWW, "assets/fonts"));
let css = "";
for (const [pkg, file, family, style, weight] of [["inter", "inter-latin-wght-normal", "Inter", "normal", "100 900"], ["inter", "inter-latin-ext-wght-normal", "Inter", "normal", "100 900"],
  ["source-serif-4", "source-serif-4-latin-opsz-normal", "Source Serif 4", "normal", "200 900"], ["source-serif-4", "source-serif-4-latin-opsz-italic", "Source Serif 4", "italic", "200 900"]]) {
  fs.copyFileSync(path.join(HERE, "node_modules/@fontsource-variable", pkg, "files", file + ".woff2"), path.join(WWW, "assets/fonts", file + ".woff2"));
  const range = file.includes("latin-ext") ? "unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF;" : "";
  css += `@font-face{font-family:"${family}";font-style:${style};font-weight:${weight};font-display:swap;${range}src:url("../fonts/${file}.woff2") format("woff2")}\n`;
}
fs.writeFileSync(path.join(WWW, "assets/css/fonts.css"), css);
const account = path.join(WWW, "assets/js/account.js"), lib = /var LIB = "https:[^"]+";/, src = fs.readFileSync(account, "utf8");
if (!lib.test(src)) throw new Error("account.js: LIB not found");
fs.writeFileSync(account, src.replace(lib, 'var LIB = new URL("supabase.js", document.currentScript.src).href;'));
fs.copyFileSync(path.join(HERE, "node_modules/@supabase/supabase-js/dist/umd/supabase.js"), path.join(WWW, "assets/js/supabase.js"));

const broken = [];
for (const f of pages) {
  const dir = posix(path.relative(WWW, path.dirname(f)));
  let html = fs.readFileSync(f, "utf8");
  const swap = (from, to) => { if (!(from instanceof RegExp ? from.test(html) : html.includes(from))) throw new Error(`${f}: ${from} not found`); html = html.replace(from, to); };
  html = html.replace(/<link rel="(?:alternate|preconnect|manifest)"[^>]*>/g, "");
  const up = "../".repeat(dir ? dir.split("/").length : 0);
  swap(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]*>/, `<link rel="stylesheet" href="${up}assets/css/fonts.css">`);
  swap("initial-scale=1\"", "initial-scale=1,viewport-fit=cover\"");
  swap(/<html lang="(fr|en)">/, '<html lang="$1" class="is-app is-native">');
  swap("</head>", `<link rel="stylesheet" href="${up}assets/css/native.css"><script src="${up}assets/js/native.js"></script></head>`);
  html = html.replace(/(href|src)="(?![a-z][a-z0-9+.-]*:|#|\/\/|data:)([^"#?]*)([^"]*)"/g, (all, attr, link, rest) => {
    if (!link) return all;
    const target = path.posix.normalize(path.posix.join(dir, link)).replace(/^\.\/?$/, "");
    if (LEFT.test(target.replace(/\/$/, "") || "index.html") || LEFT.test(target)) return `${attr}="${SITE}${target}${rest}"`;
    const file = target === "" || target.endsWith("/") ? target + "index.html" : target;
    if (!fs.existsSync(path.join(WWW, file))) broken.push(`${dir}: ${link}`);
    return `${attr}="${link}${file === target ? "" : (link === "" || link.endsWith("/") ? "" : "/") + "index.html"}${rest}"`;
  });
  fs.writeFileSync(f, html);
}
if (broken.length) throw new Error("links without a file:\n" + [...new Set(broken)].slice(0, 20).join("\n"));
const all = files(WWW), size = all.reduce((n, f) => n + fs.statSync(f).size, 0);
console.log(`OK: ${pages.length} pages, ${clips.size} sounds, ${all.length} files, ${(size / 1e6).toFixed(0)} MB`);

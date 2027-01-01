/* Runs first on every page of the store app (Google Play, App Store); bundled by scripts/prepare.mjs. The website never loads it.
   It gives the site what only an app can do: sounds kept on the phone, a daily reminder, voice recording. */
import { Capacitor } from "@capacitor/core";
import { App } from "@capacitor/app";
import { Browser } from "@capacitor/browser";
import { LocalNotifications } from "@capacitor/local-notifications";

const FR = document.documentElement.lang === "fr", SITE = "https://jg-s-learning-english.pages.dev/";
const tr = (en, fr) => (FR ? fr : en);
const ROOT = new URL("../../", document.currentScript.src).href;
const BUNDLED = new Set(__CLIPS__); // sounds delivered with the app (level A1)
const el = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text) x.textContent = text; return x; };
const button = (text, cls = "button button-outline") => { const b = el("button", cls, text); b.type = "button"; return b; };

/* ---- Sounds: in the app (A1), else kept on the phone after the first listening ---- */
let opening = null;
const db = () => opening || (opening = new Promise((ok, ko) => {
  const r = indexedDB.open("jg-sounds", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("clips");
  r.onsuccess = () => ok(r.result); r.onerror = () => { opening = null; ko(r.error); };
}));
const box = async (mode, run) => { const d = await db(); return new Promise((ok, ko) => { const q = run(d.transaction("clips", mode).objectStore("clips")); q.onsuccess = () => ok(q.result); q.onerror = () => ko(q.error); }); };
const saved = id => box("readonly", s => s.get(id)).catch(() => undefined);
const remote = id => SITE + "assets/audio/" + id + ".mp3";
async function fetchClip(id) {
  const r = await fetch(remote(id)); if (!r.ok) throw new Error("clip " + r.status);
  const data = await r.arrayBuffer(); await box("readwrite", s => s.put(data, id)).catch(() => {}); return data;
}
let lastUrl = "";
async function clip(id) {
  if (BUNDLED.has(id)) return ROOT + "assets/audio/" + id + ".mp3";
  let data = await saved(id);
  if (!data) { try { data = await fetchClip(id); } catch (e) { return remote(id); } } // offline: the player fails and the phone's own voice reads
  if (lastUrl) URL.revokeObjectURL(lastUrl);
  return (lastUrl = URL.createObjectURL(new Blob([data], { type: "audio/mpeg" })));
}
window.JGApp = { native: true, platform: Capacitor.getPlatform(), site: SITE, clip };

/* ---- Links: a folder address needs its index.html inside the app; the rest of the web opens in a browser sheet ---- */
const open = url => Browser.open({ url }).catch(() => window.open(url, "_blank"));
document.addEventListener("click", ev => {
  const yt = ev.target.closest?.("[data-yt]");
  if (yt) { ev.preventDefault(); ev.stopImmediatePropagation(); open("https://www.youtube.com/watch?v=" + encodeURIComponent(yt.dataset.yt)); return; }
  const a = ev.target.closest?.("a[href]"); if (!a) return;
  const u = new URL(a.href, location.href);
  if (u.origin !== location.origin) { if (/^https?:$/.test(u.protocol)) { ev.preventDefault(); open(u.href); } return; }
  if (u.pathname.endsWith("/")) { ev.preventDefault(); u.pathname += "index.html"; location.href = u.href; }
}, true);
App.addListener("backButton", ({ canGoBack }) => { if (canGoBack) history.back(); else App.exitApp(); });

/* ---- Daily reminder (My space): written by the phone itself, no server involved ---- */
const REMINDER = "jg-app-reminder", IDS = [1, 2, 3, 4, 5, 6, 7];
const TEXTS = [["Ten minutes of English today?", "Dix minutes d’anglais aujourd’hui ?"], ["A few words to review, and it is done.", "Quelques mots à revoir, et c’est fait."],
  ["Say three sentences about your day, out loud.", "Raconte ta journée en trois phrases, à voix haute."], ["Your next lesson is ready.", "Ta prochaine leçon t’attend."],
  ["Listen, repeat, then say it your way.", "Écoute, répète, puis dis-le à ta façon."], ["One lesson at a time.", "Une leçon à la fois."], ["A short review keeps the words alive.", "Une petite révision, et les mots restent."]];
const readReminder = () => { try { return JSON.parse(localStorage.getItem(REMINDER)) || {}; } catch (e) { return {}; } };
async function setReminder(time) {
  await LocalNotifications.cancel({ notifications: IDS.map(id => ({ id })) }).catch(() => {});
  if (!time) { localStorage.setItem(REMINDER, "{}"); return true; }
  const p = await LocalNotifications.requestPermissions(); if (p.display !== "granted") return false;
  const [hour, minute] = time.split(":").map(Number);
  await LocalNotifications.schedule({ notifications: IDS.map(day => ({ id: day, title: "JG’s Learning English", body: tr(...TEXTS[day - 1]), schedule: { on: { weekday: day, hour, minute } } })) });
  localStorage.setItem(REMINDER, JSON.stringify({ time })); return true;
}
LocalNotifications.addListener("localNotificationActionPerformed", () => { location.href = ROOT + (FR ? "" : "en/") + "index.html"; });
function reminderBox() {
  const dash = document.querySelector("[data-space-dashboard]"); if (!dash) return;
  const sec = el("section", "app-box"), now = readReminder().time, row = el("div", "app-box-row"), label = el("label", "", tr("Time", "Heure")), input = el("input");
  input.type = "time"; input.required = true; input.value = now || "19:00"; label.append(" ", input);
  const save = button("", "button button-primary"), stop = button(tr("Turn off", "Désactiver")), state = el("p", "muted"); state.setAttribute("role", "status");
  const paint = msg => { const t = readReminder().time; stop.hidden = !t; save.textContent = t ? tr("Change the time", "Changer l’heure") : tr("Remind me every day", "Me le rappeler chaque jour"); state.textContent = msg || (t ? tr("Reminder every day at " + t + ".", "Rappel tous les jours à " + t + ".") : tr("No reminder for now.", "Aucun rappel pour l’instant.")); };
  save.addEventListener("click", async () => { if (!input.value) return; const ok = await setReminder(input.value).catch(() => false); paint(ok ? "" : tr("Notifications are blocked. Allow them in your phone’s settings, then try again.", "Les notifications sont bloquées. Autorise-les dans les réglages de ton téléphone, puis réessaie.")); });
  stop.addEventListener("click", async () => { await setReminder(null); paint(); });
  row.append(label, save, stop); sec.append(el("h2", "", tr("Daily reminder", "Rappel quotidien")), row, state);
  (dash.querySelector(".space-continue") || dash).after(sec); paint();
}

/* ---- Record your voice, next to the role-play of a Speak unit. The recording stays in memory and disappears when the page closes ---- */
function recorder(place) {
  const sec = el("div", "app-box"), row = el("div", "app-box-row"), rec = button(tr("● Record my voice", "● Enregistrer ma voix")), audio = el("audio"), state = el("p", "muted");
  audio.controls = true; audio.hidden = true; state.setAttribute("role", "status"); state.textContent = tr("Your recording is not sent anywhere and is not kept.", "Ton enregistrement n’est envoyé nulle part et n’est pas conservé.");
  let media = null, url = "", timer = 0;
  rec.addEventListener("click", async () => {
    if (media) { media.stop(); return; }
    let stream; try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); } catch (e) { state.textContent = tr("The microphone is blocked. Allow it in your phone’s settings, then try again.", "Le micro est bloqué. Autorise-le dans les réglages de ton téléphone, puis réessaie."); return; }
    const parts = []; media = new MediaRecorder(stream);
    media.ondataavailable = e => { if (e.data.size) parts.push(e.data); };
    media.onstop = () => { clearTimeout(timer); stream.getTracks().forEach(t => t.stop()); if (url) URL.revokeObjectURL(url); url = URL.createObjectURL(new Blob(parts, { type: media.mimeType })); media = null;
      audio.src = url; audio.hidden = false; rec.textContent = tr("● Record again", "● Recommencer"); rec.setAttribute("aria-pressed", "false"); state.textContent = tr("Listen to yourself, then compare with the model dialogue.", "Écoute-toi, puis compare avec le dialogue modèle."); };
    media.start(); timer = setTimeout(() => media?.stop(), 180000);
    rec.textContent = tr("■ Stop", "■ Arrêter"); rec.setAttribute("aria-pressed", "true"); state.textContent = tr("Recording… (three minutes at most)", "Enregistrement en cours… (trois minutes au plus)");
  });
  row.append(rec, audio); sec.append(el("h4", "", tr("Hear yourself speak", "Écoute-toi parler")), row, state); place.after(sec);
}

/* ---- Keep the sounds of a lesson or a Speak unit on the phone ---- */
function keepSounds(scope, place) {
  const ids = [...new Set([...scope.querySelectorAll("[data-speak-clips]")].flatMap(b => b.dataset.speakClips.split(" ")))].filter(id => id && !BUNDLED.has(id));
  if (!ids.length) return;
  const b = button(""), p = el("p", "app-keep"); p.append(b); if (place.matches(".lesson-aside")) place.append(p); else place.prepend(p);
  const done = () => { b.disabled = true; b.textContent = tr("✓ Sounds kept on this phone", "✓ Sons gardés sur ce téléphone"); };
  const missing = async () => { const got = await Promise.all(ids.map(saved)); return ids.filter((_, i) => !got[i]); };
  const ask = () => { b.disabled = false; b.textContent = tr("↓ Keep the sounds for offline use", "↓ Garder les sons hors connexion"); };
  missing().then(m => (m.length ? ask() : done()));
  b.addEventListener("click", async () => {
    b.disabled = true; const todo = await missing(); let n = 0;
    try { while (todo.length) { await Promise.all(todo.splice(0, 6).map(fetchClip)); n += 6; b.textContent = tr("Downloading… ", "Téléchargement… ") + Math.min(100, Math.round(100 * n / (n + todo.length))) + " %"; }
      (await missing()).length ? ask() : done(); }
    catch (e) { ask(); b.textContent = tr("No connection: try again later", "Pas de connexion : réessaie plus tard"); }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  reminderBox();
  const lesson = document.querySelector("[data-lesson-done]"), body = document.querySelector(".lesson-aside");
  if (lesson && body) keepSounds(document, body);
  document.querySelectorAll("details.speaking-unit").forEach(unit => {
    const fill = () => { if (unit.dataset.appReady) return; unit.dataset.appReady = "1"; const play = unit.querySelector("[data-roleplay]"); if (play) recorder(play); keepSounds(unit, unit.querySelector(".speaking-unit-body")); };
    if (unit.open) fill(); unit.addEventListener("toggle", fill, { once: true });
  });
});

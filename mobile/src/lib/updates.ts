// Lessons and Speak units corrected on the site since this app was made. They replace the ones inside the app, without a new version.
import type { Lang } from './store';
import './store'; // opens the phone's storage first

const SITE = process.env.EXPO_PUBLIC_CONTENT || 'https://jg-s-learning-english.pages.dev/assets/app/v1/', KEY = 'jg-fix-';
const inside: Record<Lang, Record<string, string>> = require('../content/marks.json');
type Fix = { mark: string; over: string; data: unknown };       // over: fingerprint of the text inside the app that it replaces

const known = new Map<string, Fix | null>(), listeners = new Set<() => void>();
export const onCorrection = (l: () => void) => { listeners.add(l); };

function fix(lang: Lang, id: string): Fix | null {
  const key = `${lang}-${id}`;
  if (!known.has(key)) {
    let x: Fix | null = null;
    try { x = JSON.parse(localStorage.getItem(KEY + key) || 'null'); } catch { /* unreadable: use the text inside the app */ }
    known.set(key, x?.data && x.over === inside[lang][id] ? x : null);      // a newer app has its own, newer text
  }
  return known.get(key)!;
}
export const corrected = <X,>(lang: Lang, id: string) => (fix(lang, id)?.data as X | undefined) ?? null;

/** Same kind of data at every place as in the text it replaces? Otherwise a screen could break. */
const sound = (id: string, x: any) => !!x && typeof x === 'object' && (/^[abc][12]-\d{3}$/.test(id)
  ? x.id === id && [x.goals, x.sections, x.sound, x.mistakes, x.nuances, x.words, x.exercises, x.keep, x.can, x.dialogue?.lines].every(Array.isArray) && typeof x.title === 'string'
  : Object.values(x).length > 0 && Object.values(x).every((u: any) => [u?.goals, u?.lines, u?.phrases, u?.words, u?.questions, u?.can].every(Array.isArray)));

let busy = false;
/** Fetches only the packs that hold a changed lesson. Without a connection, nothing changes. */
export async function refreshContent() {
  if (busy) return;
  busy = true;
  try {
    const r = await fetch(`${SITE}list.json`);
    if (!r.ok) return;
    const list: Record<string, Record<string, string>> = await r.json();
    for (const [pack, marks] of Object.entries(list)) {
      const lang = pack.slice(0, 2) as Lang;
      if (!inside[lang]) continue;
      const changed = Object.keys(marks).filter((id) => id in inside[lang] && marks[id] !== (fix(lang, id)?.mark ?? inside[lang][id]));
      const back = changed.filter((id) => marks[id] === inside[lang][id]), todo = changed.filter((id) => !back.includes(id));
      back.forEach((id) => { localStorage.removeItem(`${KEY}${lang}-${id}`); known.set(`${lang}-${id}`, null); });
      if (todo.length) {
        const p = await fetch(`${SITE}${pack}.json`), data = p.ok ? await p.json() : {};
        for (const id of todo) if (sound(id, data[id])) {
          const x: Fix = { mark: marks[id], over: inside[lang][id], data: data[id] };
          known.set(`${lang}-${id}`, x);
          try { localStorage.setItem(`${KEY}${lang}-${id}`, JSON.stringify(x)); } catch { /* full storage: kept until the app closes */ }
        }
      }
      if (changed.length) listeners.forEach((l) => l());
    }
  } catch { /* no connection: keep what is here */ } finally { busy = false; }
}

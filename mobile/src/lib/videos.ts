// Long videos of the channel. The list inside the app is completed by the one on the site, so a new video needs no new version of the app.
import { useMemo, useSyncExternalStore } from 'react';
import './store'; // opens the phone's storage first

type List = Record<string, [id: string, from: string]>;
const KEY = 'jg-videos-v1', SITE = 'https://jg-s-learning-english.pages.dev/assets/videos.json';
const ok = (x: unknown): x is List => !!x && typeof x === 'object' && Object.values(x).every((v) => Array.isArray(v) && /^[\w-]{11}$/.test(v[0]) && typeof v[1] === 'string');
function kept(): List | null { try { const x = JSON.parse(localStorage.getItem(KEY) || 'null'); return ok(x) ? x : null; } catch { return null; } }

let list: List = { ...require('../content/videos.json'), ...kept() };
const listeners = new Set<() => void>();
export async function refreshVideos() {
  try {
    const r = await fetch(SITE), x: unknown = r.ok ? await r.json() : null;
    if (!ok(x)) return;
    localStorage.setItem(KEY, JSON.stringify(x));
    list = { ...list, ...x };
    listeners.forEach((l) => l());
  } catch { /* no connection: keep the known list */ }
}

/** Lesson id -> YouTube id, only for the videos already public. */
export function useVideos(): Record<string, string> {
  const all = useSyncExternalStore((l) => { listeners.add(l); return () => { listeners.delete(l); }; }, () => list, () => list);
  return useMemo(() => Object.fromEntries(Object.entries(all).filter(([, [, from]]) => !from || Date.parse(from) <= Date.now()).map(([k, [id]]) => [k, id])), [all]);
}
export const poster = (id: string) => `https://i.ytimg.com/vi/${id}/mqdefault.jpg`;

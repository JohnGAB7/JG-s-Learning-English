// Everything the learner does, kept on the phone. Nothing here leaves it, except finished items when signed in (account.ts).
import 'expo-sqlite/localStorage/install';
import { useSyncExternalStore } from 'react';

export type Lang = 'fr' | 'en';
export type Level = 'A1' | 'A2' | 'B1' | 'B2' | 'C1';
export const LEVELS: Level[] = ['A1', 'A2', 'B1', 'B2', 'C1'];
export type PartId = 'learn' | 'traps' | 'listen' | 'words' | 'practise' | 'recap';
export type Score = { ok: number; n: number };
export type State = {
  ready: boolean;
  lang: Lang;
  level: Level;
  goal: number;                                       // activities a day
  theme: 'auto' | 'light' | 'dark';
  reminder: string | null;                            // "19:00"
  tiles: boolean;                                     // answer with word tiles instead of the keyboard
  parts: Record<string, Partial<Record<PartId, Score>>>;
  lessons: Record<string, string>;                    // finished lesson -> date
  talks: Record<string, string>;                      // finished talk, e.g. "daily-routine-a1" -> date
  cards: Record<string, { s: number; d: string }>;    // word -> step and next day (same steps as the site)
  fresh: { d: string; n: number };                    // new words met today
  days: Record<string, number>;                       // day -> activities
  drafts: Record<string, string>;
  last: string | null;                                // last opened lesson
};

const KEY = 'jg-app-v1';
const START: State = {
  ready: false, lang: 'fr', level: 'A1', goal: 2, theme: 'auto', reminder: null, tiles: false, parts: {}, lessons: {}, talks: {},
  cards: {}, fresh: { d: '', n: 0 }, days: {}, drafts: {}, last: null,
};

function read(): State {
  try { return { ...START, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { return START; }
}
let state = read();
const listeners = new Set<() => void>();

export const get = () => state;
export function set(change: Partial<State> | ((s: State) => Partial<State>)) {
  state = { ...state, ...(typeof change === 'function' ? change(state) : change) };
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* full storage: keep going in memory */ }
  listeners.forEach((l) => l());
}
const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l); }; };
export function useStore<T>(pick: (s: State) => T): T {
  return useSyncExternalStore(subscribe, () => pick(state), () => pick(state));
}

export function day(plus = 0): string {
  const d = new Date();
  d.setDate(d.getDate() + plus);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

/** One more activity today (a lesson part, a talk, a review session). */
export function countActivity() {
  set((s) => ({ days: { ...s.days, [day()]: (s.days[day()] || 0) + 1 } }));
}

export function finishPart(lesson: string, part: PartId, score: Score) {
  set((s) => {
    const old = s.parts[lesson]?.[part];
    const best = old && old.n && score.n && old.ok / old.n > score.ok / score.n ? old : score;
    return { parts: { ...s.parts, [lesson]: { ...s.parts[lesson], [part]: best } } };
  });
  countActivity();
}
export const finishLesson = (id: string) => set((s) => ({ lessons: { ...s.lessons, [id]: s.lessons[id] || new Date().toISOString() } }));
export const finishTalk = (key: string) => { set((s) => ({ talks: { ...s.talks, [key]: s.talks[key] || new Date().toISOString() } })); countActivity(); };

/** Days practised in a row, today or yesterday included. */
export function streak(days: Record<string, number>): number {
  let n = 0;
  for (let i = days[day()] ? 0 : -1; days[day(i)]; i--) n++;
  return n;
}

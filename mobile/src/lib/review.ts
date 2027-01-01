// Word cards: same steps as the site (today, then 3, 7, 30 and 90 days), ten new words a day.
import { index, lesson, Word } from './content';
import { day, get, Lang, set, State } from './store';

const STEPS = [0, 3, 7, 30, 90];
const NEW = 10, MAX = 30;
export type Card = Word & { lesson: string };

/** Lessons whose words the learner has met. */
export const met = (s: State) => index(s.lang).lessons.filter((l) => s.lessons[l.id] || s.parts[l.id]?.words);

export function counts(s: State) {
  const words = new Set(met(s).flatMap((l) => l.words));
  let due = 0, fresh = 0, known = 0;
  words.forEach((w) => { const c = s.cards[w]; if (!c) fresh++; else { if (c.d <= day()) due++; if (c.s >= 3) known++; } });
  const room = Math.max(0, NEW - (s.fresh.d === day() ? s.fresh.n : 0));
  return { total: words.size, due, fresh: Math.min(fresh, room), known, today: Math.min(MAX, due) + Math.min(fresh, room) };
}

export function session(lang: Lang): Card[] {
  const s = get(), old: Card[] = [], fresh: Card[] = [], seen = new Set<string>();
  const room = Math.max(0, NEW - (s.fresh.d === day() ? s.fresh.n : 0));
  for (const l of met(s)) {
    const wanted = l.words.filter((w) => !seen.has(w) && (!s.cards[w] || s.cards[w].d <= day()));
    l.words.forEach((w) => seen.add(w));
    if (!wanted.length) continue;
    lesson(lang, l.id)?.words.forEach((w) => { if (wanted.includes(w.w)) (s.cards[w.w] ? old : fresh).push({ ...w, lesson: l.id }); });
  }
  old.sort((a, b) => s.cards[a.w].d.localeCompare(s.cards[b.w].d));
  return [...old.slice(0, MAX), ...fresh.slice(0, room)];
}

export function mark(word: string, ok: boolean) {
  set((s) => {
    const old = s.cards[word], step = ok ? Math.min(STEPS.length - 1, (old?.s ?? 0) + 1) : 0;
    const fresh = old ? s.fresh : { d: day(), n: (s.fresh.d === day() ? s.fresh.n : 0) + 1 };
    return { cards: { ...s.cards, [word]: { s: step, d: day(STEPS[step]) } }, fresh };
  });
}
export const nextDate = (s: State) => Object.values(s.cards).map((c) => c.d).filter((d) => d > day()).sort()[0];

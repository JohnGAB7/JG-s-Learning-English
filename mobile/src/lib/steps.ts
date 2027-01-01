// Turns one lesson into short screens, one idea or one question at a time.
import type { Lesson, Line, Said, Word } from './content';
import type { PartId } from './store';

const Grade: {
  make: (q: string, a: string, brief: string) => (value: string) => boolean;
  options: (q: string, answers: string[], brief: string) => string[] | null;
  shared: (answers: string[], brief: string) => string[] | null;
  squash: (s: string) => string;
} = require('../content/grade.js');

export type Step =
  | { kind: 'goals'; title: string; intro: string; goals: string[] }
  | { kind: 'section'; section: Lesson['sections'][number]; index: number; of: number }
  | { kind: 'sound'; formula: string; sound: string[] }
  | { kind: 'nuances'; items: Lesson['nuances'] }
  | { kind: 'choice'; brief: string; question: string; options: string[]; answer: string; why?: string; test: (v: string) => boolean }
  | { kind: 'tiles'; brief: string; question: string; tiles: string[]; answer: string; test: (v: string) => boolean; sound?: Said; tr?: string }
  | { kind: 'text'; brief: string; question: string; tiles: string[] | null; answer: string; test: (v: string) => boolean }
  | { kind: 'dialogue'; scene: string; lines: Line[] }
  | { kind: 'words'; words: Word[] }
  | { kind: 'match'; pairs: { w: string; def: string }[] }
  | { kind: 'free'; brief: string; model: string; id: string }
  | { kind: 'keep'; keep: string[]; formula: string }
  | { kind: 'mission'; mission: NonNullable<Lesson['mission']> }
  | { kind: 'can'; can: string[]; homework: string };
export const isQuestion = (s: Step) => s.kind === 'choice' || s.kind === 'tiles' || s.kind === 'text' || s.kind === 'match';

/** Same order every time for the same text, so that a screen does not move when it is drawn again. */
export function shuffle<T>(list: T[], seed: string): T[] {
  let h = 7;
  for (const c of seed) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) { h = (h * 1103515245 + 12345) >>> 0; const j = (h >>> 8) % (i + 1); [out[i], out[j]] = [out[j], out[i]]; }
  return out;
}
const words = (s: string) => s.trim().split(/\s+/);
const same = (a: string) => (v: string) => Grade.squash(v) === Grade.squash(a);

/** "Listen and put the words in order", from a short example that has its recording. */
function build(x: Said & { note: string }, brief: string): Step | null {
  const n = words(x.say);
  if (x.say !== x.en || n.length < 4 || n.length > 9 || !x.clips.length || /[—–:;“”"(]/.test(x.en) || x.clips.length > 1) return null;
  const end = /[.!?]$/.exec(x.en)?.[0] ?? '';
  const bare = end ? x.en.slice(0, -1) : x.en;
  return { kind: 'tiles', brief, question: '', tiles: shuffle(words(bare), x.en), answer: x.en, test: same(x.en), sound: x, tr: x.note };
}

/** Words to place: those of the answer, plus those of the question, so that the answer is not given away. */
function help(q: string, a: string): string[] | null {
  const first = a.split(/\s+\/\s+/)[0].replace(/\s*\([^)]*\)/g, '').trim();
  const mine = words(first.replace(/[.!?]$/, ''));
  if (mine.length < 3 || mine.length > 14 || /_{2,}/.test(q) || /…/.test(a)) return null;
  const english = mine.filter((w) => Grade.squash(q).split(' ').includes(Grade.squash(w))).length >= mine.length / 2;
  const extra = english ? words(q.replace(/\([^)]*\)|[.!?]$/g, '')).filter((w) => w && !mine.some((m) => Grade.squash(m) === Grade.squash(w)) && Grade.squash(w)).slice(0, 4) : [];
  return shuffle([...mine, ...extra], q);
}

export function steps(l: Lesson, part: PartId, t: (fr: string, en: string) => string): Step[] {
  if (part === 'learn') {
    const out: Step[] = [{ kind: 'goals', title: l.title, intro: l.intro, goals: l.goals }];
    let made = 0;
    l.sections.forEach((section, index) => {
      out.push({ kind: 'section', section, index, of: l.sections.length });
      if (made < 4) for (const x of section.examples) { const s = build(x, t('Écoute, puis remets la phrase dans l’ordre.', 'Listen, then put the sentence in order.')); if (s) { out.push(s); made++; break; } }
    });
    out.push({ kind: 'sound', formula: l.formula, sound: l.sound });
    return out;
  }
  if (part === 'traps') {
    const out: Step[] = l.mistakes.map((m) => ({ kind: 'choice', brief: t('Quelle phrase est correcte ?', 'Which sentence is correct?'), question: '', options: shuffle([m.wrong, m.right], m.right), answer: m.right, why: m.why, test: (v: string) => v === m.right }));
    if (l.nuances.length) out.push({ kind: 'nuances', items: l.nuances });
    return out;
  }
  if (part === 'listen') return [{ kind: 'dialogue', scene: l.dialogue.scene, lines: l.dialogue.lines }];
  if (part === 'words') {
    const out: Step[] = [];
    for (let i = 0; i < l.words.length; i += 5) {
      const five = l.words.slice(i, i + 5);
      out.push({ kind: 'words', words: five });
      if (five.length > 2) out.push({ kind: 'match', pairs: five.map((x) => ({ w: x.w, def: x.def })) });
    }
    return out;
  }
  if (part === 'practise') {
    const out: Step[] = [];
    l.exercises.forEach((x, xi) => {
      const brief = `${x.title} ${x.brief}`;
      if (x.items.length === 1 && /^(exemple|example|sample|model)/i.test(x.items[0][0])) { out.push({ kind: 'free', brief: x.brief, model: x.items[0][1], id: `${l.id}-${xi}` }); return; }
      const shared = Grade.shared(x.items.map((i) => i[1]), brief);
      x.items.forEach(([q, a]) => {
        const test = Grade.make(q, a, brief), options = shared ?? Grade.options(q, [], brief);
        if (options && (shared || options.some(test))) { out.push({ kind: 'choice', brief: x.brief, question: q.replace(/\s*\(([^()]*\s\/\s[^()]*)\)/, shared ? '$&' : ' ___'), options, answer: a, test }); return; }
        const given = q.split(/\s+\/\s+/);
        if (given.length > 2 && Grade.squash(given.join(' ')).split(' ').sort().join() === Grade.squash(a).split(' ').sort().join()) { out.push({ kind: 'tiles', brief: x.brief, question: '', tiles: given, answer: a, test }); return; }
        out.push({ kind: 'text', brief: x.brief, question: q, tiles: help(q, a), answer: a, test });
      });
    });
    return out;
  }
  const out: Step[] = [{ kind: 'keep', keep: l.keep, formula: l.formula }];
  if (l.mission) out.push({ kind: 'mission', mission: l.mission });
  out.push({ kind: 'can', can: l.can.length ? l.can : l.goals, homework: l.homework });
  return out;
}

import { corrected, onCorrection } from './updates';
import { Lang, Level, LEVELS, PartId, State, useStore } from './store';

export type Said = { en: string; say: string; clips: string[] };
export type Line = Said & { who: string; tr?: string };
export type Word = { w: string; ex: string; def: string; trap?: string; say?: string; clips?: string[] };
export type Lesson = {
  id: string; n: number; level: Level; title: string; intro: string; goals: string[]; warmup: string[];
  sections: { title: string; text: string[]; table: { head: string[]; rows: string[][] } | null; examples: (Said & { note: string })[]; note: string }[];
  formula: string; sound: string[]; mistakes: { wrong: string; right: string; why: string }[]; nuances: { ok: string; better: string; why: string }[];
  dialogue: { scene: string; lines: Line[] }; words: Word[]; exercises: { title: string; brief: string; items: [string, string][] }[];
  mission: { scene: string; lines: (Said & { tr: string })[]; todo: string[] } | null; can: string[]; homework: string; keep: string[]; links: number[];
};
export type Pair = { en: string; tr: string };
export type Talk = {
  level: Level; scene: string; goals: string[]; lines: Line[]; phrases: Pair[]; words: Word[]; grammar: string; sound: string;
  questions: Pair[]; roleplay: string; free: string; writing: string; can: string[];
};
export type LessonInfo = { id: string; n: number; level: Level; title: string; goal: string; words: string[] };
export type TopicInfo = { id: string; universe: string; title: string; about: string; levels: Level[] };
export type Index = { lessons: LessonInfo[]; topics: TopicInfo[]; universes: { id: string; title: string; about: string }[] };

type Loaders = Record<Lang, { index: () => Index; lessons: Record<string, () => Lesson>; topics: Record<string, () => Partial<Record<Level, Talk>>> }>;
const load: Loaders = require('../content/load.js');
export const roleplay: Record<Level, { surprises: string[]; returns: string[]; time: string[] }> = require('../content/roleplay.json');

const lists: Partial<Record<Lang, Index>> = {};
onCorrection(() => { delete lists.fr; delete lists.en; });
/** Titles, goals and words of every lesson, with those of the corrected lessons. */
export const index = (lang: Lang): Index => lists[lang] ??= (() => {
  const own = load[lang].index();
  return { ...own, lessons: own.lessons.map((x) => { const l = corrected<Lesson>(lang, x.id); return l ? { id: x.id, n: x.n, level: x.level, title: l.title, goal: l.goals[0], words: l.words.map((w) => w.w) } : x; }) };
})();
export const lesson = (lang: Lang, id: string): Lesson | undefined => load[lang].lessons[id] && (corrected<Lesson>(lang, id) ?? load[lang].lessons[id]());
export const topic = (lang: Lang, id: string) => load[lang].topics[id] && (corrected<Partial<Record<Level, Talk>>>(lang, id) ?? load[lang].topics[id]());
export function useIndex() { return index(useStore((s) => s.lang)); }

export const PARTS: PartId[] = ['learn', 'traps', 'listen', 'words', 'practise', 'recap'];
export const LEVEL_NAME: Record<Level, [string, string]> = {
  A1: ['Je découvre', 'I am starting'], A2: ['Je me débrouille', 'I get by'], B1: ['Je deviens autonome', 'I manage on my own'],
  B2: ['Je m’exprime avec aisance', 'I speak with ease'], C1: ['Je maîtrise les nuances', 'I master the nuances'],
};

/** First lesson not finished, from the chosen level on. The last opened lesson comes first while it is unfinished. */
export function nextLesson(s: State, all: LessonInfo[]): LessonInfo {
  if (s.last && !s.lessons[s.last]) { const open = all.find((x) => x.id === s.last); if (open) return open; }
  const from = LEVELS.indexOf(s.level);
  return all.find((x) => LEVELS.indexOf(x.level) >= from && !s.lessons[x.id]) ?? all.find((x) => !s.lessons[x.id]) ?? all[0];
}

/** The summary sheet of a lesson: same content as the PDF made by tools/fiches_lecons.py, in the chosen language. */
export function sheet(l: Lesson) {
  const gaps = (x: Lesson['exercises'][number]) => x.items.filter(([q, a]) => q.includes('___') && q.length < 90 && a.length < 40);
  const ex = l.exercises.find((x) => gaps(x).length >= 2);
  return { formula: l.formula, keep: l.keep.slice(0, 4), mistakes: l.mistakes.slice(0, 3), brief: (ex ?? l.exercises[0]).brief, items: ex ? gaps(ex).slice(0, 3) : l.exercises[0].items.slice(0, 2) };
}

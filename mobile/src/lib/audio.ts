// Plays the recorded sentences: inside the app for level A1, else from the phone's storage, else from the site (then kept).
import { AudioPlayer, createAudioPlayer, setAudioModeAsync } from 'expo-audio';
import { Directory, File, Paths } from 'expo-file-system';
import * as Speech from 'expo-speech';
import { useSyncExternalStore } from 'react';
import { Platform } from 'react-native';
import type { Lesson, Talk } from './content';

const SITE = 'https://jg-s-learning-english.pages.dev/assets/audio/';
const inside: Record<string, number> = require('../content/sounds.js');
const web = Platform.OS === 'web';

let player: AudioPlayer | null = null;
let run = 0;
let playing: string | null = null;
let stopNow: (() => void) | null = null;
const listeners = new Set<() => void>();
const say = (key: string | null) => { playing = key; listeners.forEach((l) => l()); };
export const usePlaying = () => useSyncExternalStore((l) => { listeners.add(l); return () => { listeners.delete(l); }; }, () => playing, () => playing);

const folder = () => new Directory(Paths.document, 'sounds');
const kept = (id: string) => new File(folder(), `${id}.mp3`);
export const has = (id: string) => id in inside || (!web && kept(id).exists);

async function save(id: string): Promise<void> {
  if (web || has(id)) return;
  const dir = folder();
  if (!dir.exists) dir.create({ intermediates: true, idempotent: true });
  // Written under another name first: a download cut half-way must never be taken for a finished one.
  const part = new File(dir, `${id}.part`);
  if (part.exists) part.delete();
  await File.downloadFileAsync(`${SITE}${id}.mp3`, part);
  if (!kept(id).exists) await part.move(kept(id)); else part.delete();
}

async function source(id: string): Promise<number | string> {
  if (id in inside) return inside[id];
  if (web) return `${SITE}${id}.mp3`;
  await save(id);
  return kept(id).uri;
}

/** Plays one sound to its end. Resolves false when it could not be played. */
function one(src: number | string, rate: number): Promise<boolean> {
  return new Promise((ok) => {
    if (!player) player = createAudioPlayer(null, { updateInterval: 100 });
    const p = player;
    let started = false;
    const end = (good: boolean) => { clearTimeout(guard); sub.remove(); stopNow = null; ok(good); };
    const sub = p.addListener('playbackStatusUpdate', (s) => { if (s.playing) started = true; if (started && s.didJustFinish) end(true); });
    const guard = setTimeout(() => end(started), 30000);
    stopNow = () => { p.pause(); end(true); };
    p.replace(src);
    p.setPlaybackRate(rate);
    p.play();
  });
}
const voice = (text: string, rate: number) => new Promise<boolean>((ok) => {
  const end = () => { stopNow = null; ok(true); };
  stopNow = () => { Speech.stop(); end(); };
  Speech.speak(text, { language: 'en-GB', rate: rate * 0.95, onDone: end, onStopped: end, onError: end });
});
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export function stop() { run++; stopNow?.(); say(null); }

/** Reads one or several texts. `key` tells the screen which button is playing. Resolves true when nothing interrupted it. */
export async function play(key: string, items: { say: string; clips?: string[] }[], opt: { rate?: number; gap?: number; onItem?: (i: number) => void } = {}): Promise<boolean> {
  const again = playing === key;
  stop();
  if (again && items.length === 1) return false;            // a second touch stops
  const me = ++run, rate = opt.rate ?? 1;
  say(key);
  for (let i = 0; i < items.length; i++) {
    opt.onItem?.(i);
    const ids = items[i].clips ?? [];
    let good = ids.length > 0;
    for (const id of ids) {
      if (!good) break;
      try { const src = await source(id); if (me !== run) return false; good = await one(src, rate); } catch { good = false; }
      if (me !== run) return false;
    }
    if (!good && items[i].say) { await voice(items[i].say, rate); if (me !== run) return false; }
    if (opt.gap && i < items.length - 1) { await wait(opt.gap); if (me !== run) return false; }
  }
  say(null);
  return true;
}
export async function playFile(key: string, uri: string) { stop(); const me = ++run; say(key); await one(uri, 1); if (me === run) say(null); }

export const quietMode = () => setAudioModeAsync({ playsInSilentMode: true, allowsRecording: false });

/* ---- Sounds kept for later, without a connection ---- */
export const lessonClips = (l: Lesson) => [...new Set([...l.sections.flatMap((s) => s.examples), ...l.dialogue.lines, ...l.words, ...(l.mission?.lines ?? [])].flatMap((x) => x.clips ?? []))];
export const talkClips = (u: Talk) => [...new Set(u.lines.flatMap((x) => x.clips))];
export const allKept = (ids: string[]) => ids.every(has);

/** Downloads missing sounds, six at a time. Returns how many could not be fetched. */
export async function download(ids: string[], progress: (done: number, all: number) => void, cancelled: () => boolean = () => false): Promise<number> {
  const todo = ids.filter((id) => !has(id));
  let next = 0, done = 0, failed = 0;
  progress(0, todo.length);
  await Promise.all(Array.from({ length: 6 }, async () => {
    while (next < todo.length && !cancelled() && failed < 12) {
      const id = todo[next++];
      try { await save(id); } catch { failed++; }
      progress(++done, todo.length);
    }
  }));
  return failed;
}
export function keptSize(): number { try { return web || !folder().exists ? 0 : folder().size ?? 0; } catch { return 0; } }
export function removeKept() { stop(); if (!web && folder().exists) folder().delete(); }

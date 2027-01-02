import { useEffect, useMemo, useState } from 'react';
import { Pressable, ScrollView, TextInput, View } from 'react-native';
import { Lesson, Word } from '../lib/content';
import { play } from '../lib/audio';
import { bad, good, tick } from '../lib/feel';
import { useT } from '../lib/i18n';
import { shuffle, Step } from '../lib/steps';
import { set, useStore } from '../lib/store';
import { SANS, SEMI, useTheme } from '../lib/theme';
import { Recorder } from './Recorder';
import { Button, Card, Listen, Points, Row, T } from './ui';

export type Value = string;
type Ask<K extends Step['kind']> = { step: Extract<Step, { kind: K }>; value: Value; setValue: (v: Value) => void; locked: boolean };

const Brief = ({ children }: { children: string }) => <T look="label">{children}</T>;
const Question = ({ children }: { children: string }) => <T look="title">{children}</T>;

/* ---- Reading ---- */
export function Goals({ step }: { step: Extract<Step, { kind: 'goals' }> }) {
  const t = useT();
  return <><T look="big">{step.title}</T><T>{step.intro}</T><Card><T look="label">{t('À la fin, tu sauras', 'At the end, you will be able to')}</T><Points items={step.goals} /></Card></>;
}

function Table({ table }: { table: NonNullable<Lesson['sections'][number]['table']> }) {
  const c = useTheme(), cols = table.head.length, wide = cols > 3, cell = { padding: 11, ...(wide ? { width: 124 } : { flex: 1 }) };   // the text sits in its own box: measured directly as a flex item, Android gives it too much height
  const body = (
    <View style={{ borderRadius: 14, overflow: 'hidden', borderWidth: 1, borderColor: c.line }}>
      {table.head.some(Boolean) ? <View style={{ flexDirection: 'row', backgroundColor: c.sageSoft }}>{table.head.map((h, i) => <View key={i} style={cell}><T look="label" color="ink">{h}</T></View>)}</View> : null}
      {table.rows.map((r, i) => <View key={i} style={{ flexDirection: 'row', backgroundColor: c.card, borderTopWidth: i || table.head.some(Boolean) ? 1 : 0, borderColor: c.line }}>{r.map((x, j) => <View key={j} style={cell}><T style={{ fontSize: 15, lineHeight: 21, fontFamily: j ? SANS : SEMI }}>{x}</T></View>)}</View>)}
    </View>
  );
  return wide ? <ScrollView horizontal showsHorizontalScrollIndicator>{body}</ScrollView> : body;
}

export function Section({ step, id }: { step: Extract<Step, { kind: 'section' }>; id: string }) {
  const t = useT(), s = step.section;
  return (
    <>
      <View><T look="label">{t(`Point ${step.index + 1} sur ${step.of}`, `Point ${step.index + 1} of ${step.of}`)}</T><T look="title">{s.title}</T></View>
      {s.text.map((x, i) => <T key={i}>{x}</T>)}
      {s.table ? <Table table={s.table} /> : null}
      {s.examples.length ? <Card style={{ gap: 14 }}>{s.examples.map((x, i) => (
        <Row key={i} style={{ alignItems: 'flex-start' }}>
          {x.say ? <Listen id={`${id}-${step.index}-${i}`} say={x.say} clips={x.clips} size={38} /> : <View style={{ width: 38 }} />}
          <View style={{ flex: 1 }}><T look="strong" lang="en">{x.en}</T><T look="small">{x.note}</T></View>
        </Row>))}</Card> : null}
      {s.note ? <Card tone="gold"><T>{s.note}</T></Card> : null}
    </>
  );
}

export function Sound({ step }: { step: Extract<Step, { kind: 'sound' }> }) {
  const t = useT();
  return <><T look="title">{t('La formule et les sons', 'The pattern and the sounds')}</T><Card tone="gold"><T look="strong">{step.formula}</T></Card><Card><T look="label">{t('Prononciation', 'Pronunciation')}</T><Points items={step.sound} icon="volume-1" /></Card></>;
}
export function Nuances({ step }: { step: Extract<Step, { kind: 'nuances' }> }) {
  const t = useT();
  return <><T look="title">{t('Correct, mais il y a mieux', 'Correct, but there is better')}</T>{step.items.map((x, i) => <Card key={i}><T>{x.ok}</T><T look="strong">{x.better}</T><T look="small">{x.why}</T></Card>)}</>;
}
export function Words({ words, id }: { words: Word[]; id: string }) {
  const t = useT();
  return (
    <>
      <T look="title">{t('Tes mots', 'Your words')}</T>
      {words.map((x, i) => (
        <Card key={x.w}>
          <Row style={{ alignItems: 'flex-start' }}>
            <View style={{ flex: 1 }}><T look="head" lang="en">{x.w}</T><T look="small">{x.def}</T></View>
            <Listen id={`${id}-w${i}-${x.w}`} say={x.say ?? `${x.w}. ${x.ex}`} clips={x.clips} />
          </Row>
          <T lang="en">{x.ex}</T>
          {x.trap ? <T look="small" color="bad">{x.trap}</T> : null}
        </Card>))}
    </>
  );
}
export function Keep({ step }: { step: Extract<Step, { kind: 'keep' }> }) {
  const t = useT();
  return <><T look="title">{t('L’essentiel à retenir', 'What to remember')}</T><Card tone="gold"><T look="strong">{step.formula}</T></Card><Card><Points items={step.keep} /></Card></>;
}
export function Mission({ step, id }: { step: Extract<Step, { kind: 'mission' }>; id: string }) {
  const t = useT(), m = step.mission;
  return (
    <>
      <T look="title">{t('Ta mission', 'Your mission')}</T><Card tone="soft"><T>{m.scene}</T></Card>
      <Points items={m.todo} icon="chevron-right" />
      <Card style={{ gap: 14 }}><T look="label">{t('Pour t’aider', 'To help you')}</T>{m.lines.map((x, i) => <Row key={i} style={{ alignItems: 'flex-start' }}><Listen id={`${id}-m${i}`} say={x.say} clips={x.clips} size={38} /><View style={{ flex: 1 }}><T look="strong" lang="en">{x.en}</T><T look="small">{x.tr}</T></View></Row>)}</Card>
      <Recorder id={`${id}-mission`} />
    </>
  );
}
export function Can({ items, homework }: { items: string[]; homework?: string }) {
  const t = useT(), c = useTheme(), [on, setOn] = useState<boolean[]>([]);
  return (
    <>
      <T look="title">{t('Où en es-tu ?', 'Where are you now?')}</T><T>{t('Touche ce que tu sais faire.', 'Touch what you can do.')}</T>
      {items.map((x, i) => (
        <Pressable key={i} accessibilityRole="checkbox" accessibilityState={{ checked: !!on[i] }} onPress={() => { tick(); setOn((o) => { const n = [...o]; n[i] = !n[i]; return n; }); }} style={{ flexDirection: 'row', gap: 12, padding: 16, borderRadius: 16, borderWidth: 1.5, borderColor: on[i] ? c.good : c.line, backgroundColor: on[i] ? c.goodSoft : c.card }}>
          <View style={{ width: 24, height: 24, borderRadius: 12, borderWidth: 1.5, borderColor: on[i] ? c.good : c.muted, backgroundColor: on[i] ? c.good : 'transparent' }} /><T style={{ flex: 1 }}>{x}</T>
        </Pressable>))}
      {homework ? <Card tone="gold"><T look="label" color="goldInk">{t('Pour demain, dix minutes', 'For tomorrow, ten minutes')}</T><T>{homework}</T></Card> : null}
    </>
  );
}

/* ---- Answering ---- */
export function Choice({ step, value, setValue, locked }: Ask<'choice'>) {
  const c = useTheme();
  return (
    <>
      <Brief>{step.brief}</Brief>{step.question ? <Question>{step.question.replace(/_{2,}/g, '____')}</Question> : null}
      <View style={{ gap: 10 }}>{step.options.map((o) => {
        const on = value === o, right = locked && step.test(o), wrong = locked && on && !right;
        return (
          <Pressable key={o} accessibilityRole="radio" accessibilityState={{ checked: on }} disabled={locked} onPress={() => { tick(); setValue(o); }} style={{ padding: 17, borderRadius: 18, borderWidth: 2, borderColor: right ? c.good : wrong ? c.bad : on ? c.gold : c.line, backgroundColor: right ? c.goodSoft : wrong ? c.badSoft : on ? c.goldSoft : c.card }}>
            <T look="strong" lang="en" color="ink">{o}</T>
          </Pressable>);
      })}</View>
    </>
  );
}

function Tiles({ tiles, value, setValue, locked }: { tiles: string[]; value: string; setValue: (v: string) => void; locked: boolean }) {
  const c = useTheme(), t = useT(), [used, setUsed] = useState<number[]>([]);
  useEffect(() => { if (!value) setUsed([]); }, [value]);
  const put = (next: number[]) => { tick(); setUsed(next); setValue(next.map((i) => tiles[i]).join(' ')); };
  const look = { paddingHorizontal: 14, minHeight: 46, justifyContent: 'center' as const, borderRadius: 14, borderWidth: 1.5, borderColor: c.line, backgroundColor: c.card };
  return (
    <>
      <View accessibilityLabel={t('Ta phrase', 'Your sentence')} style={{ minHeight: 116, borderRadius: 18, borderWidth: 1.5, borderStyle: 'dashed', borderColor: c.sage, padding: 12, flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignContent: 'flex-start' }}>
        {used.length ? used.map((i, k) => <Pressable key={i} accessibilityRole="button" disabled={locked} onPress={() => put(used.filter((_, j) => j !== k))} style={[look, { backgroundColor: c.goldSoft, borderColor: c.gold }]}><T lang="en" color="ink">{tiles[i]}</T></Pressable>) : <T look="small">{t('Touche les mots dans le bon ordre.', 'Touch the words in the right order.')}</T>}
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {tiles.map((w, i) => <Pressable key={i} accessibilityRole="button" disabled={locked || used.includes(i)} onPress={() => put([...used, i])} style={[look, used.includes(i) && { opacity: 0.22 }]}><T lang="en" color="ink">{w}</T></Pressable>)}
      </View>
    </>
  );
}
export function Build({ step, value, setValue, locked, id }: Ask<'tiles'> & { id: string }) {
  const s = step.sound;
  useEffect(() => { if (s) { const go = setTimeout(() => play(id, [s]), 350); return () => clearTimeout(go); } }, [id]);
  return <><Brief>{step.brief}</Brief>{s ? <Row><Listen id={id} say={s.say} clips={s.clips} size={64} /><Listen id={id} say={s.say} clips={s.clips} slow /></Row> : null}<Tiles tiles={step.tiles} value={value} setValue={setValue} locked={locked} /></>;
}

export function Write({ step, value, setValue, locked, onSubmit }: Ask<'text'> & { onSubmit: () => void }) {
  const c = useTheme(), t = useT(), tiles = useStore((s) => s.tiles) && !!step.tiles;
  return (
    <>
      <Brief>{step.brief}</Brief><Question>{step.question.replace(/_{2,}/g, '____')}</Question>
      {tiles ? <Tiles tiles={step.tiles!} value={value} setValue={setValue} locked={locked} /> : (
        <TextInput value={value} onChangeText={setValue} editable={!locked} autoCapitalize="none" autoCorrect={false} spellCheck={false} multiline={step.answer.length > 40} submitBehavior="blurAndSubmit" onSubmitEditing={() => value.trim() && onSubmit()} returnKeyType="done"
          accessibilityLabel={t('Ta réponse', 'Your answer')} placeholder={t('Écris en anglais', 'Write in English')} placeholderTextColor={c.muted}
          style={{ fontFamily: SANS, fontSize: 18, color: c.ink, backgroundColor: c.card, borderWidth: 2, borderColor: c.line, borderRadius: 18, padding: 16, minHeight: step.answer.length > 40 ? 110 : 60, textAlignVertical: 'top' }} />)}
      {step.tiles && !locked ? <Button kind="plain" icon={tiles ? 'edit-3' : 'grid'} title={tiles ? t('Écrire au clavier', 'Use the keyboard') : t('M’aider avec des mots', 'Help me with words')} onPress={() => { setValue(''); set({ tiles: !tiles }); }} /> : null}
    </>
  );
}

/** Five words, five meanings. Ends by itself: value becomes "ok:<mistakes>". */
export function Match({ step, value, setValue }: Ask<'match'>) {
  const c = useTheme(), t = useT();
  const left = useMemo(() => shuffle(step.pairs, 'a' + step.pairs[0].w), [step]), right = useMemo(() => shuffle(step.pairs, 'b' + step.pairs[0].def), [step]);
  const [a, setA] = useState<string | null>(null), [b, setB] = useState<string | null>(null), [done, setDone] = useState<string[]>([]), [miss, setMiss] = useState(0), [wrong, setWrong] = useState(false);
  useEffect(() => {
    if (!a || !b) return;
    if (a === b) { good(); const all = [...done, a]; setDone(all); setA(null); setB(null); if (all.length === step.pairs.length) setValue(`ok:${miss}`); return; }
    bad(); setWrong(true); setMiss((n) => n + 1);
    const go = setTimeout(() => { setWrong(false); setA(null); setB(null); }, 600);
    return () => clearTimeout(go);
  }, [a, b]);
  const tile = (key: string, text: string, on: boolean, press: () => void, en: boolean) => {
    const ok = done.includes(key);
    return <Pressable key={key} accessibilityRole="button" accessibilityState={{ selected: on, disabled: ok }} disabled={ok || wrong || !!value} onPress={() => { tick(); press(); }} style={{ minHeight: 70, padding: 10, borderRadius: 16, borderWidth: 2, justifyContent: 'center', borderColor: ok ? c.good : on ? (wrong ? c.bad : c.gold) : c.line, backgroundColor: ok ? c.goodSoft : on ? (wrong ? c.badSoft : c.goldSoft) : c.card, opacity: ok ? 0.55 : 1 }}><T look={en ? 'strong' : 'small'} color="ink" center lang={en ? 'en' : undefined}>{text}</T></Pressable>;
  };
  return (
    <>
      <Brief>{t('Associe chaque mot à son sens.', 'Match each word with its meaning.')}</Brief>
      <Row style={{ alignItems: 'flex-start' }}>
        <View style={{ flex: 2, gap: 10 }}>{left.map((p) => tile(p.w, p.w, a === p.w, () => setA(p.w), true))}</View>
        <View style={{ flex: 3, gap: 10 }}>{right.map((p) => tile(p.w, p.def, b === p.w, () => setB(p.w), false))}</View>
      </Row>
    </>
  );
}

export function Free({ brief, model, id }: { brief: string; model?: string; id: string }) {
  const c = useTheme(), t = useT(), text = useStore((s) => s.drafts[id] ?? ''), [see, setSee] = useState(false);
  return (
    <>
      <T look="title">{t('À toi', 'Your turn')}</T><T>{brief}</T>
      <TextInput value={text} onChangeText={(v) => set((s) => ({ drafts: { ...s.drafts, [id]: v } }))} multiline autoCorrect={false} spellCheck={false} accessibilityLabel={t('Ton texte', 'Your text')} placeholder={t('Écris en anglais', 'Write in English')} placeholderTextColor={c.muted}
        style={{ fontFamily: SANS, fontSize: 17, lineHeight: 26, color: c.ink, backgroundColor: c.card, borderWidth: 2, borderColor: c.line, borderRadius: 18, padding: 16, minHeight: 170, textAlignVertical: 'top' }} />
      <T look="small">{t('Ton texte reste sur ce téléphone.', 'Your text stays on this phone.')}</T>
      {model ? see ? <Card tone="gold"><T look="label" color="goldInk">{t('Un exemple', 'An example')}</T><T lang="en">{model}</T></Card> : <Button kind="line" icon="eye" title={t('Comparer avec un exemple', 'Compare with an example')} onPress={() => setSee(true)} /> : null}
    </>
  );
}

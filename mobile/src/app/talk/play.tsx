import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Chat } from '../../components/Chat';
import { Recorder } from '../../components/Recorder';
import { Bar, Button, Card, IconButton, Listen, Row, T } from '../../components/ui';
import { play, stop } from '../../lib/audio';
import { roleplay, topic as load } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { shuffle } from '../../lib/steps';
import { countActivity, Level, useStore } from '../../lib/store';
import { useTheme } from '../../lib/theme';

export default function TalkPlay() {
  const { topic, level, mode } = useLocalSearchParams<{ topic: string; level: Level; mode: 'scene' | 'interview' }>();
  const t = useT(), c = useTheme(), inset = useSafeAreaInsets(), lang = useStore((s) => s.lang), u = load(lang, topic)![level]!, key = `${topic}-${level.toLowerCase()}`;
  const [at, setAt] = useState(0), [help, setHelp] = useState(false), extra = roleplay[level];
  const asks = useMemo(() => {
    const own = u.questions.map((q) => ({ en: q.en, tr: q.tr, surprise: false })), odd = shuffle(extra.surprises, String(Date.now()))[0];
    return [...own.slice(0, -1), { en: odd, tr: '', surprise: true }, ...own.slice(-1)];
  }, [topic, level, lang]);
  const ask = asks[at], last = at >= asks.length;
  useEffect(() => () => stop(), []);
  useEffect(() => { if (mode === 'interview' && ask) { setHelp(false); const go = setTimeout(() => play(`${key}-q${at}`, [{ say: ask.en }]), 400); return () => clearTimeout(go); } }, [at, mode]);
  const close = () => router.back();
  const bar = <Row style={{ paddingTop: inset.top + 8, paddingHorizontal: 12, paddingBottom: 8 }}><IconButton name="x" label={t('Fermer', 'Close')} onPress={close} />{mode === 'interview' ? <><Bar value={at / asks.length} /><View style={{ width: 20 }} /></> : null}</Row>;
  if (mode === 'scene') return <View style={{ flex: 1, backgroundColor: c.bg, paddingBottom: inset.bottom }}>{bar}<Chat id={key} scene={u.scene} lines={u.lines} doneLabel={t('Terminer', 'Finish')} onDone={() => { countActivity(); close(); }} /></View>;
  return (
    <View style={{ flex: 1, backgroundColor: c.bg }}>{bar}
      <ScrollView contentContainerStyle={{ padding: 20, gap: 18, width: '100%', maxWidth: 640, alignSelf: 'center' }}>
        {last ? <><T look="label">{t('Pour finir', 'To finish')}</T><T look="title">{u.free}</T></> : <>
          <T look="label">{ask.surprise ? t('Question surprise', 'Surprise question') : t(`Question ${at + 1} sur ${asks.length}`, `Question ${at + 1} of ${asks.length}`)}</T>
          <Row style={{ alignItems: 'flex-start' }}><T look="title" style={{ flex: 1 }} lang="en">{ask.en}</T><Listen id={`${key}-q${at}`} say={ask.en} size={52} /></Row>
          {help && ask.tr ? <T>{ask.tr}</T> : null}
          {ask.surprise ? <Card tone="gold"><T look="label" color="goldInk">{t('Réponds, puis reviens au sujet', 'Answer, then come back to the subject')}</T>{extra.returns.map((x) => <T key={x} lang="en" look="strong">{x}</T>)}</Card> : null}
          {help ? <Card tone="soft"><T look="label">{t('Gagner du temps', 'Gain a few seconds')}</T>{extra.time.map((x) => <T key={x} lang="en">{x}</T>)}<T look="label" style={{ marginTop: 6 }}>{t('Expressions', 'Expressions')}</T>{u.phrases.map((x) => <T key={x.en} lang="en">{x.en}</T>)}</Card>
            : <Button kind="plain" icon="life-buoy" title={t('M’aider', 'Help me')} onPress={() => setHelp(true)} />}
        </>}
        <Recorder id={`${key}-${at}`} />
      </ScrollView>
      <View style={{ padding: 20, paddingBottom: inset.bottom + 14 }}><Button kind="line" title={last ? t('Terminer', 'Finish') : t('Question suivante', 'Next question')} onPress={() => { stop(); if (last) { countActivity(); close(); } else setAt(at + 1); }} /></View>
    </View>
  );
}

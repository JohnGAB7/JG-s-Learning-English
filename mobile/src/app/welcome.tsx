import { getLocales } from 'expo-localization';
import { Image, View } from 'react-native';
import { useEffect, useState } from 'react';
import { Button, Card, Pill, Row, Screen, T } from '../components/ui';
import { LEVEL_NAME } from '../lib/content';
import { useT } from '../lib/i18n';
import { setReminder } from '../lib/reminders';
import { LEVELS, set, useStore } from '../lib/store';
import { useTheme } from '../lib/theme';

export const TIMES = ['07:30', '12:30', '18:00', '19:00', '21:00'];
export default function Welcome() {
  const t = useT(), c = useTheme(), { lang, level, goal } = useStore((s) => s), [page, setPage] = useState(0), [time, setTime] = useState<string | null>(null);
  useEffect(() => { set({ lang: getLocales()[0]?.languageCode === 'en' ? 'en' : 'fr' }); }, []);
  const end = async () => { if (time) await setReminder(time).catch(() => false); set({ ready: true }); };
  return (
    <Screen footer={<Button title={page < 2 ? t('Continuer', 'Continue') : t('Commencer', 'Start')} onPress={() => (page < 2 ? setPage(page + 1) : end())} />}>
      <Row gap={6} style={{ marginBottom: 12 }}>{[0, 1, 2].map((i) => <View key={i} style={{ height: 5, flex: 1, borderRadius: 3, backgroundColor: i <= page ? c.gold : c.soft }} />)}</Row>
      {page === 0 ? <>
        <Image source={require('../../assets/logo.png')} style={{ width: 128, height: 128, alignSelf: 'center', marginVertical: 12 }} accessibilityLabel="JG’s Learning English" />
        <T look="big" center>{t('Bienvenue', 'Welcome')}</T>
        <T center>{t('Un peu d’anglais chaque jour : des leçons courtes, des dialogues où tu parles, et tes mots qui reviennent au bon moment.', 'A little English every day: short lessons, dialogues where you speak, and words that come back at the right time.')}</T>
        <T look="label" style={{ marginTop: 12 }}>{t('Les explications sont en', 'Explanations are in')}</T>
        <Row><Pill title="Français" on={lang === 'fr'} onPress={() => set({ lang: 'fr' })} /><Pill title="English" on={lang === 'en'} onPress={() => set({ lang: 'en' })} /></Row>
      </> : page === 1 ? <>
        <T look="big">{t('Où commences-tu ?', 'Where do you start?')}</T><T>{t('Tu pourras changer à tout moment.', 'You can change at any time.')}</T>
        {LEVELS.map((l) => <Card key={l} onPress={() => set({ level: l })} style={{ borderColor: l === level ? c.gold : c.line, borderWidth: 2, backgroundColor: l === level ? c.goldSoft : c.card }}><Row><T look="title" style={{ width: 44 }}>{l}</T><T look="strong" style={{ flex: 1 }}>{t(...LEVEL_NAME[l])}</T></Row></Card>)}
      </> : <>
        <T look="big">{t('Ton rythme', 'Your pace')}</T><T>{t('Une activité dure de cinq à dix minutes : une partie de leçon, un dialogue ou tes mots.', 'An activity takes five to ten minutes: part of a lesson, a dialogue or your words.')}</T>
        <T look="label">{t('Activités par jour', 'Activities a day')}</T>
        <Row>{[1, 2, 3, 4].map((n) => <Pill key={n} title={String(n)} on={goal === n} onPress={() => set({ goal: n })} />)}</Row>
        <T look="label" style={{ marginTop: 12 }}>{t('Un rappel, si tu veux', 'A reminder, if you like')}</T>
        <Row style={{ flexWrap: 'wrap' }} gap={8}><Pill title={t('Sans rappel', 'No reminder')} on={!time} onPress={() => setTime(null)} />{TIMES.map((x) => <Pill key={x} title={x} on={time === x} onPress={() => setTime(x)} />)}</Row>
      </>}
    </Screen>
  );
}

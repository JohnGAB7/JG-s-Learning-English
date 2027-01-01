import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import { Bar, Card, Icon, IconName, Pill, Row, Screen, T } from '../../components/ui';
import { LEVEL_NAME, useIndex } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { setReminder } from '../../lib/reminders';
import { counts } from '../../lib/review';
import { LEVELS, set, streak, useStore } from '../../lib/store';
import { TIMES } from '../welcome';

export default function Me() {
  const t = useT(), s = useStore((x) => x), all = useIndex().lessons, [refused, setRefused] = useState(false);
  const many = (n: number, fr: string, en: string) => t(n > 1 ? fr + 's' : fr, n === 1 ? en : en + 's');
  const numbers: [number, string][] = [[Object.keys(s.lessons).length, many(Object.keys(s.lessons).length, 'leçon', 'lesson')], [Object.keys(s.talks).length, many(Object.keys(s.talks).length, 'situation', 'situation')], [counts(s).known, t('mots bien connus', 'words well known')], [streak(s.days), streak(s.days) > 1 ? t('jours de suite', 'days in a row') : t('jour de suite', 'day in a row')]];
  const choose = async (time: string | null) => setRefused(!(await setReminder(time).catch(() => false)));
  const link = (icon: IconName, title: string, go: () => void) => <Card onPress={go} key={title}><Row><Icon name={icon} /><T look="strong" color="ink" style={{ flex: 1 }}>{title}</T><Icon name="chevron-right" /></Row></Card>;
  const block = (title: string, pills: { k: string; title: string; on: boolean; go: () => void }[]) => <View style={{ gap: 10 }}><T look="label">{title}</T><Row style={{ flexWrap: 'wrap' }} gap={8}>{pills.map((p) => <Pill key={p.k} title={p.title} on={p.on} onPress={p.go} />)}</Row></View>;
  return (
    <Screen>
      <T look="big">{t('Ma progression', 'My progress')}</T>
      <Row gap={10} style={{ flexWrap: 'wrap' }}>{numbers.map(([n, l]) => <Card key={l} style={{ flexGrow: 1, flexBasis: '44%', gap: 0 }}><T look="big">{n}</T><T look="small">{l}</T></Card>)}</Row>
      <Card style={{ gap: 14 }}>{LEVELS.map((l) => { const own = all.filter((x) => x.level === l), n = own.filter((x) => s.lessons[x.id]).length; return <Row key={l}><T look="strong" color="ink" style={{ width: 34 }}>{l}</T><Bar value={n / own.length} /><T look="label" style={{ width: 52, textAlign: 'right' }}>{`${n} / ${own.length}`}</T></Row>; })}</Card>
      <T look="title" style={{ marginTop: 10 }}>{t('Réglages', 'Settings')}</T>
      {block(t('Explications en', 'Explanations in'), [{ k: 'fr', title: 'Français', on: s.lang === 'fr', go: () => set({ lang: 'fr' }) }, { k: 'en', title: 'English', on: s.lang === 'en', go: () => set({ lang: 'en' }) }])}
      {block(t(`Mon niveau : ${LEVEL_NAME[s.level][0]}`, `My level: ${LEVEL_NAME[s.level][1]}`), LEVELS.map((l) => ({ k: l, title: l, on: s.level === l, go: () => set({ level: l, last: null }) })))}
      {block(t('Activités par jour', 'Activities a day'), [1, 2, 3, 4].map((n) => ({ k: String(n), title: String(n), on: s.goal === n, go: () => set({ goal: n }) })))}
      {block(t('Rappel quotidien', 'Daily reminder'), [{ k: 'no', title: t('Aucun', 'None'), on: !s.reminder, go: () => choose(null) }, ...TIMES.map((x) => ({ k: x, title: x, on: s.reminder === x, go: () => choose(x) }))])}
      {refused ? <T look="small" color="bad">{t('Les notifications sont bloquées. Autorise-les dans les réglages du téléphone.', 'Notifications are blocked. Allow them in the phone settings.')}</T> : null}
      {block(t('Apparence', 'Appearance'), ([['auto', t('Comme le téléphone', 'Like the phone')], ['light', t('Clair', 'Light')], ['dark', t('Sombre', 'Dark')]] as const).map(([k, title]) => ({ k, title, on: s.theme === k, go: () => set({ theme: k }) })))}
      <View style={{ gap: 10, marginTop: 6 }}>
        {link('download', t('Sons sans connexion', 'Sounds without a connection'), () => router.push('/sounds'))}
        {link('user', t('Mon compte', 'My account'), () => router.push('/account'))}
        {link('shield', t('Confidentialité', 'Privacy'), () => router.push('/privacy'))}
      </View>
    </Screen>
  );
}

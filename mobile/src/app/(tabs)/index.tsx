import { router } from 'expo-router';
import { useMemo } from 'react';
import { View } from 'react-native';
import { Bar, Card, Icon, Listen, Ring, Row, Screen, T } from '../../components/ui';
import { lesson, nextLesson, PARTS, useIndex } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { counts } from '../../lib/review';
import { day, streak, useStore } from '../../lib/store';
import { useTheme } from '../../lib/theme';

export default function Today() {
  const t = useT(), c = useTheme(), s = useStore((x) => x), all = useIndex();
  const next = nextLesson(s, all.lessons), done = PARTS.filter((p) => s.parts[next.id]?.[p]).length;
  const today = s.days[day()] || 0, row = streak(s.days), cards = counts(s);
  const date = Math.floor(Date.now() / 864e5);
  const talks = all.topics.filter((x) => x.levels.includes(s.level) && !s.talks[`${x.id}-${s.level.toLowerCase()}`]);
  const talk = talks[date % Math.max(1, talks.length)];
  const word = useMemo(() => { const own = all.lessons.filter((l) => l.level === s.level), l = lesson(s.lang, own[date % own.length].id)!; return l.words[date % l.words.length]; }, [s.lang, s.level, date]);
  const hour = new Date().getHours();
  const week = Array.from({ length: 7 }, (_, i) => day(i - 6));
  return (
    <Screen>
      <T look="big">{hour < 18 && hour > 4 ? t('Bonjour', 'Hello') : t('Bonsoir', 'Good evening')}</T>
      <Card>
        <Row gap={18}>
          <Ring value={today / s.goal}><T look="strong">{`${today}/${s.goal}`}</T></Ring>
          <View style={{ flex: 1, gap: 4 }}>
            <T look="head">{today >= s.goal ? t('Objectif atteint', 'Goal reached') : t('Ton objectif du jour', 'Your goal today')}</T>
            <T look="small">{today >= s.goal && row < 2 ? t('À demain pour la suite.', 'See you tomorrow for more.') : row > 1 ? t(`${row} jours de suite.`, `${row} days in a row.`) : t('Quelques minutes suffisent.', 'A few minutes are enough.')}</T>
          </View>
        </Row>
        <Row style={{ justifyContent: 'space-between', marginTop: 8 }} gap={4}>{week.map((d) => <View key={d} style={{ alignItems: 'center', gap: 6 }}>
          <View style={{ width: 28, height: 28, borderRadius: 14, alignItems: 'center', justifyContent: 'center', backgroundColor: s.days[d] ? c.gold : c.soft }}>{s.days[d] ? <Icon name="check" size={15} color="#12211F" /> : null}</View>
          <T look="label" color={d === day() ? 'ink' : 'muted'}>{new Date(d + 'T12:00').toLocaleDateString(s.lang === 'fr' ? 'fr-FR' : 'en-GB', { weekday: 'narrow' })}</T></View>)}</Row>
      </Card>
      <Card tone="main" onPress={() => router.push({ pathname: '/lesson/[id]', params: { id: next.id } })}>
        <T look="label" color={c.dark ? 'gold' : '#D9BF8C'}>{done ? t('Continuer la leçon', 'Continue the lesson') : t('Ta prochaine leçon', 'Your next lesson')}</T>
        <T look="title" color="#F7F5EF">{next.title}</T>
        <T look="small" color="#CDD5CC">{next.level} · {next.n}</T>
        <Row style={{ marginTop: 8 }}><Bar value={done / PARTS.length} color="#D9BF8C" track="#315C57" /><Icon name="arrow-right" color="#F7F5EF" /></Row>
      </Card>
      {talk ? <Card tone="soft" onPress={() => router.push({ pathname: '/talk/[topic]', params: { topic: talk.id, level: s.level } })}>
        <Row gap={14}><Icon name="message-circle" size={26} /><View style={{ flex: 1 }}><T look="label">{t('Parler aujourd’hui', 'Speak today')}</T><T look="head">{talk.title}</T></View><Icon name="chevron-right" /></Row>
      </Card> : null}
      <Card onPress={() => (cards.today ? router.push('/cards') : router.push('/words'))}>
        <Row gap={14}><Icon name="layers" size={26} /><View style={{ flex: 1 }}><T look="label">{t('Mes mots', 'My words')}</T><T look="head">{cards.today ? t(`${cards.today} ${cards.today > 1 ? 'cartes' : 'carte'} pour aujourd’hui`, `${cards.today} ${cards.today > 1 ? 'cards' : 'card'} for today`) : t('Rien à revoir aujourd’hui', 'Nothing to review today')}</T></View><Icon name="chevron-right" /></Row>
      </Card>
      <Card tone="gold">
        <T look="label" color="goldInk">{t('Le mot du jour', 'Word of the day')}</T>
        <Row style={{ alignItems: 'flex-start' }}><View style={{ flex: 1, gap: 2 }}><T look="title" lang="en">{word.w}</T><T look="small">{word.def}</T></View><Listen id="today" say={word.say ?? word.w} clips={word.clips} /></Row>
        <T lang="en">{word.ex}</T>
      </Card>
    </Screen>
  );
}

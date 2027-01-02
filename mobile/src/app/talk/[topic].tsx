import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { ScrollView, View } from 'react-native';
import { Can, Free } from '../../components/Steps';
import { Button, Card, Head, Icon, IconName, Listen, Pill, Points, Row, Screen, T } from '../../components/ui';
import { topic as load, useIndex } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { finishTalk, Level, LEVELS, useStore } from '../../lib/store';
import { sync } from '../../lib/account';
import { useTheme } from '../../lib/theme';

export default function TalkHome() {
  const p = useLocalSearchParams<{ topic: string; level: Level }>(), t = useT(), c = useTheme(), lang = useStore((s) => s.lang), talks = useStore((s) => s.talks);
  const info = useIndex().topics.find((x) => x.id === p.topic), units = load(lang, p.topic), [level, setLevel] = useState<Level>(units?.[p.level] ? p.level : LEVELS.find((l) => units?.[l]) ?? 'A1');
  const u = units?.[level];
  if (!info || !u) return <Screen><Head onBack={() => router.back()} /><T>{t('Cette situation n’existe pas.', 'This situation does not exist.')}</T></Screen>;
  const key = `${p.topic}-${level.toLowerCase()}`, done = !!talks[key];
  const go = (icon: IconName, mode: 'scene' | 'interview', title: string, about: string) => <Card tone="main" onPress={() => router.push({ pathname: '/talk/play', params: { topic: p.topic, level, mode } })}><Row gap={14}><Icon name={icon} size={26} color="#D9BF8C" /><View style={{ flex: 1 }}><T look="head" color="#F7F5EF">{title}</T><T look="small" color="#CDD5CC">{about}</T></View><Icon name="chevron-right" color="#F7F5EF" /></Row></Card>;
  return (
    <Screen footer={<Button kind={done ? 'line' : 'main'} icon={done ? 'check' : undefined} title={done ? t('Situation terminée', 'Situation finished') : t('J’ai terminé cette situation', 'I have finished this situation')} disabled={done} onPress={() => { finishTalk(key); sync(); }} />}>
      <Head title={t('Parler', 'Speak')} onBack={() => router.back()} right={done ? <Icon name="check-circle" color={c.good} /> : null} />
      <T look="big">{info.title}</T>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>{info.levels.slice().sort().map((l) => <Pill key={l} title={l} on={l === level} onPress={() => setLevel(l)} />)}</ScrollView>
      <T>{u.scene}</T>
      {go('message-circle', 'scene', t('Jouer la scène', 'Act the scene'), t('Prends un rôle, l’application fait l’autre', 'Take one part, the app plays the other'))}
      {go('mic', 'interview', t('Répondre à l’oral', 'Answer out loud'), t('Des questions, dont une qui sort du sujet', 'Questions, and one that changes the subject'))}
      <T look="title" style={{ marginTop: 8 }}>{t('Pour te préparer', 'To get ready')}</T>
      <Card style={{ gap: 14 }}><T look="label">{t('Expressions', 'Expressions')}</T>{u.phrases.map((x, i) => <Row key={i}><View style={{ flex: 1 }}><T look="strong" lang="en">{x.en}</T><T look="small">{x.tr}</T></View><Listen id={`${key}-p${i}`} say={x.en.replace(/…/g, '')} size={38} /></Row>)}</Card>
      <Card style={{ gap: 14 }}><T look="label">{t('Mots', 'Words')}</T>{u.words.map((x, i) => <Row key={i}><View style={{ flex: 1 }}><T look="strong" lang="en">{x.w}</T><T look="small">{x.def}</T><T look="small" color="text" lang="en">{x.ex}</T></View><Listen id={`${key}-w${i}`} say={`${x.w}. ${x.ex}`} size={38} /></Row>)}</Card>
      <Card><T look="label">{t('La grammaire utile', 'Useful grammar')}</T><T>{u.grammar}</T></Card>
      <Card><T look="label">{t('Prononciation', 'Pronunciation')}</T><T>{u.sound}</T></Card>
      <Card tone="soft"><T look="label">{t('À deux, si tu peux', 'With someone, if you can')}</T><T>{u.roleplay}</T></Card>
      <Free key={key} brief={u.writing} id={`talk-${key}`} />
      <Can key={'can-' + key} items={u.can} />
      <T look="label">{t('Objectifs', 'Goals')}</T><Points items={u.goals} />
    </Screen>
  );
}

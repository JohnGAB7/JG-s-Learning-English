import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import { Button, Card, Icon, Listen, Ring, Row, Screen, T } from '../../components/ui';
import { lesson } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { counts, met, nextDate } from '../../lib/review';
import { useStore } from '../../lib/store';
import { useTheme } from '../../lib/theme';

export default function WordsTab() {
  const t = useT(), c = useTheme(), s = useStore((x) => x), n = counts(s), mine = met(s), [open, setOpen] = useState<string | null>(null), when = nextDate(s);
  if (!n.total) return <Screen><T look="big">{t('Mes mots', 'My words')}</T><Card tone="soft"><T look="head">{t('Ta collection est vide pour l’instant.', 'Your collection is empty for now.')}</T><T>{t('Fais la partie « Mots » d’une leçon : ses mots arrivent ici, puis reviennent après 3, 7, 30 et 90 jours.', 'Do the “Words” part of a lesson: its words come here, then return after 3, 7, 30 and 90 days.')}</T></Card><Button title={t('Choisir une leçon', 'Choose a lesson')} onPress={() => router.push('/learn')} /></Screen>;
  return (
    <Screen>
      <T look="big">{t('Mes mots', 'My words')}</T>
      <Card>
        <Row gap={18}><Ring value={n.known / n.total} color={c.good}><T look="strong">{n.known}</T></Ring><View style={{ flex: 1 }}><T look="head">{t(`sur ${n.total} mots bien connus`, `of ${n.total} words well known`)}</T><T look="small">{t(`${n.due} à revoir, ${n.fresh} nouveaux`, `${n.due} to review, ${n.fresh} new`)}</T></View></Row>
        {n.today ? <Button style={{ marginTop: 8 }} icon="play" title={t('Commencer', 'Start')} onPress={() => router.push('/cards')} /> : <T>{when ? t(`Tout est à jour. Prochaine révision le ${new Date(when + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' })}.`, `All up to date. Next review on ${new Date(when + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long' })}.`) : t('Tout est à jour.', 'All up to date.')}</T>}
      </Card>
      <T look="label">{t('Par leçon', 'By lesson')}</T>
      {mine.map((l) => (
        <Card key={l.id} onPress={() => setOpen(open === l.id ? null : l.id)}>
          <Row><View style={{ flex: 1 }}><T look="strong" color="ink">{l.title}</T><T look="small">{l.level} · {t(`${l.words.length} mots`, `${l.words.length} words`)}</T></View><Icon name={open === l.id ? 'chevron-up' : 'chevron-down'} /></Row>
          {open === l.id ? lesson(s.lang, l.id)!.words.map((w, i) => <Row key={w.w} style={{ borderTopWidth: 1, borderColor: c.line, paddingTop: 10 }}><View style={{ flex: 1 }}><T look="strong" lang="en">{w.w}</T><T look="small">{w.def}</T></View><Listen id={`list-${l.id}-${i}`} say={w.say ?? w.w} clips={w.clips} size={38} /></Row>) : null}
        </Card>))}
    </Screen>
  );
}

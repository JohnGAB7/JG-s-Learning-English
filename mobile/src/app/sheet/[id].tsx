import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Platform, Pressable, View } from 'react-native';
import { Button, Head, Icon, Row, Screen, T } from '../../components/ui';
import { lesson, sheet, useIndex } from '../../lib/content';
import { tick } from '../../lib/feel';
import { useT } from '../../lib/i18n';
import { savePdf, sharePdf } from '../../lib/pdf';
import { useStore } from '../../lib/store';
import { SERIF, SHEET } from '../../lib/theme';

/** The summary sheet of one lesson, readable without a connection. */
export default function Sheet() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <One key={id} id={id} />;
}

function One({ id }: { id: string }) {
  const t = useT(), lang = useStore((s) => s.lang), all = useIndex().lessons, l = lesson(lang, id), [seen, setSeen] = useState(false), [busy, setBusy] = useState(''), [failed, setFailed] = useState(false);
  if (!l) return <Screen><Head onBack={() => router.back()} /><T>{t('Cette fiche n’existe pas.', 'This sheet does not exist.')}</T></Screen>;
  const f = sheet(l), at = all.findIndex((x) => x.id === id);
  const go = (n: number) => router.replace({ pathname: '/sheet/[id]', params: { id: all[n].id } });
  const pdf = async (what: 'save' | 'share') => { setBusy(what); setFailed(false); await (what === 'save' ? savePdf : sharePdf)(l, lang).catch(() => setFailed(true)); setBusy(''); };
  const label = (x: string) => <T look="label" color={SHEET.gold}>{x}</T>;
  return (
    <Screen footer={<Row gap={10}>
      <Button kind="line" icon="arrow-left" title={t('Précédente', 'Previous')} disabled={at < 1} onPress={() => go(at - 1)} style={{ flex: 1, paddingHorizontal: 10 }} />
      <Button title={t('Suivante', 'Next')} disabled={at >= all.length - 1} onPress={() => go(at + 1)} style={{ flex: 1, paddingHorizontal: 10 }} />
    </Row>}>
      <Head title={t('Fiche résumé', 'Summary sheet')} onBack={() => router.back()} />
      <View style={{ backgroundColor: SHEET.bg, borderRadius: 24, padding: 20, gap: 14 }}>
        <View style={{ alignSelf: 'flex-start', backgroundColor: SHEET.gold, borderRadius: 20, paddingHorizontal: 14, paddingVertical: 5 }}><T look="label" color={SHEET.deep}>{`${l.level} · ${t('leçon', 'lesson')} ${l.n}`}</T></View>
        <T look="title" color={SHEET.text}>{l.title}</T>
        <View style={{ backgroundColor: SHEET.box, borderLeftWidth: 4, borderLeftColor: SHEET.gold, borderRadius: 14, padding: 14 }}><T color={SHEET.text} style={{ fontFamily: SERIF }}>{f.formula}</T></View>
        {label(t('L’essentiel', 'Key points'))}
        <View style={{ gap: 8 }}>{f.keep.map((x, i) => <Row key={i} gap={10} style={{ alignItems: 'flex-start' }}><T color={SHEET.gold}>•</T><T color={SHEET.text} style={{ flex: 1 }}>{x}</T></Row>)}</View>
        {label(t('Ne dis pas / Dis', 'Don’t say / Say'))}
        <View style={{ backgroundColor: SHEET.deep, borderRadius: 14, padding: 14, gap: 12 }}>{f.mistakes.map((m, i) => <View key={i} style={{ gap: 3 }}>
          <Row gap={10} style={{ alignItems: 'flex-start' }}><View style={{ marginTop: 4 }}><Icon name="x" size={17} color={SHEET.bad} /></View><T color={SHEET.soft} style={{ flex: 1 }}>{m.wrong}</T></Row>
          <Row gap={10} style={{ alignItems: 'flex-start' }}><View style={{ marginTop: 4 }}><Icon name="check" size={17} color={SHEET.good} /></View><T look="strong" color={SHEET.text} style={{ flex: 1 }}>{m.right}</T></Row>
        </View>)}</View>
        <View style={{ borderWidth: 1.5, borderStyle: 'dashed', borderColor: SHEET.gold, borderRadius: 14, padding: 14, gap: 10 }}>
          {label(t('À toi', 'Your turn'))}<T look="small" color={SHEET.soft}>{f.brief}</T>
          {f.items.map(([q, a], i) => <View key={i}><T color={SHEET.text}>{`${i + 1}. ${q}`}</T>{seen ? <T look="strong" color={SHEET.good}>{a}</T> : null}</View>)}
          <Pressable accessibilityRole="button" onPress={() => { tick(); setSeen(!seen); }} style={{ minHeight: 44, justifyContent: 'center' }}><T look="strong" color={SHEET.gold}>{seen ? t('Cacher les réponses', 'Hide the answers') : t('Voir les réponses', 'Show the answers')}</T></Pressable>
        </View>
      </View>
      {Platform.OS === 'web' ? null : <View style={{ gap: 10 }}>
        <Button icon="download" busy={busy === 'save'} disabled={!!busy} title={t('Télécharger en PDF', 'Download as PDF')} onPress={() => pdf('save')} />
        <T look="small" center>{t('Choisis « Enregistrer au format PDF », puis le dossier.', 'Choose “Save as PDF”, then the folder.')}</T>
        <Button kind="line" icon="share-2" busy={busy === 'share'} disabled={!!busy} title={t('Partager', 'Share')} onPress={() => pdf('share')} />
        {failed ? <T center color="bad">{t('Le PDF n’a pas pu être préparé. Réessaie.', 'The PDF could not be made. Try again.')}</T> : null}
      </View>}
      <Button kind="line" icon="book-open" title={t('Ouvrir la leçon', 'Open the lesson')} onPress={() => router.push({ pathname: '/lesson/[id]', params: { id } })} />
    </Screen>
  );
}

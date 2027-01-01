import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { View } from 'react-native';
import { Button, Card, Head, Icon, IconName, Points, Ring, Row, Screen, T } from '../../components/ui';
import { allKept, download, lessonClips } from '../../lib/audio';
import { lesson, PARTS, useIndex } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { steps } from '../../lib/steps';
import { PartId, set, useStore } from '../../lib/store';
import { SHEET, useTheme } from '../../lib/theme';
import { useVideos } from '../../lib/videos';

export const usePartNames = (): Record<PartId, [string, string, IconName]> => {
  const t = useT();
  return {
    learn: [t('Comprendre', 'Understand'), t('La règle, pas à pas', 'The rule, step by step'), 'book-open'], traps: [t('Éviter les pièges', 'Avoid the traps'), t('Choisir la bonne phrase', 'Choose the right sentence'), 'alert-triangle'],
    listen: [t('Écouter et jouer', 'Listen and act'), t('Un dialogue, tu prends un rôle', 'A dialogue, you take a part'), 'headphones'], words: [t('Mots', 'Words'), t('Le vocabulaire en contexte', 'Vocabulary in context'), 'layers'],
    practise: [t('S’entraîner', 'Practise'), t('Une question à la fois', 'One question at a time'), 'edit-3'], recap: [t('Faire le point', 'Look back'), t('L’essentiel et une mission', 'The essentials and a task'), 'flag'],
  };
};

export default function LessonHome() {
  const { id } = useLocalSearchParams<{ id: string }>(), t = useT(), c = useTheme(), s = useStore((x) => x), names = usePartNames(), all = useIndex().lessons;
  const l = lesson(s.lang, id), video = useVideos()[id];
  useEffect(() => { if (l) set({ last: id }); }, [id]);
  const clips = useMemo(() => (l ? lessonClips(l) : []), [l]), [kept, setKept] = useState(() => allKept(clips)), [load, setLoad] = useState<[number, number] | null>(null), [failed, setFailed] = useState(false);
  useEffect(() => setKept(allKept(clips)), [clips]);
  if (!l) return <Screen><Head onBack={() => router.back()} /><T>{t('Cette leçon n’existe pas.', 'This lesson does not exist.')}</T></Screen>;
  const parts = s.parts[id] ?? {}, todo = PARTS.find((p) => !parts[p]);
  const open = (part: PartId) => router.push({ pathname: '/lesson/play', params: { id, part } });
  const keep = async () => { setFailed(false); const n = await download(clips, (a, b) => setLoad([a, b])).catch(() => 1); setLoad(null); setFailed(n > 0); setKept(allKept(clips)); };
  return (
    <Screen footer={<Button title={!todo ? t('Refaire l’entraînement', 'Practise again') : Object.keys(parts).length ? t('Continuer', 'Continue') : t('Commencer', 'Start')} onPress={() => open(todo ?? 'practise')} />}>
      <Head title={`${l.level} · ${t('leçon', 'lesson')} ${l.n}`} onBack={() => router.back()} right={s.lessons[id] ? <Icon name="check-circle" color={c.good} /> : null} />
      <T look="big">{l.title}</T><T>{l.intro}</T>
      {video ? <Card onPress={() => router.push({ pathname: '/video/[id]', params: { id } })}><Row gap={14}><Icon name="play-circle" size={24} color={c.goldInk} /><View style={{ flex: 1 }}><T look="strong" color="ink">{t('Vidéo de la leçon', 'Lesson video')}</T><T look="small">{t('Avec une connexion', 'With a connection')}</T></View><Icon name="chevron-right" /></Row></Card> : null}
      <View style={{ gap: 10 }}>{PARTS.map((p) => {
        const r = parts[p], n = p === 'practise' || p === 'traps' ? steps(l, p, t).length : 0;
        return (
          <Card key={p} onPress={() => open(p)} style={p === todo ? { borderColor: c.gold, borderWidth: 2 } : undefined}>
            <Row gap={14}>
              <Ring size={48} value={r ? (r.n ? r.ok / r.n : 1) : 0} color={c.good}><Icon name={r ? 'check' : names[p][2]} size={19} color={r ? c.good : c.ink} /></Ring>
              <View style={{ flex: 1 }}><T look="strong" color="ink">{names[p][0]}</T><T look="small">{r?.n ? t(`${r.ok} sur ${r.n}`, `${r.ok} out of ${r.n}`) : n ? t(`${n} questions`, `${n} questions`) : names[p][1]}</T></View>
              <Icon name="chevron-right" />
            </Row>
          </Card>);
      })}</View>
      <Card tone="main" onPress={() => router.push({ pathname: '/sheet/[id]', params: { id } })}><Row gap={14}><Icon name="file-text" color={SHEET.gold} /><View style={{ flex: 1 }}><T look="strong" color={SHEET.text}>{t('Fiche résumé', 'Summary sheet')}</T><T look="small" color={SHEET.soft}>{t('Toute la leçon sur une page', 'The whole lesson on one page')}</T></View><Icon name="chevron-right" color={SHEET.text} /></Row></Card>
      <Card tone="soft">
        {kept ? <Row><Icon name="check-circle" color={c.good} /><T style={{ flex: 1 }}>{t('Cette leçon marche sans connexion.', 'This lesson works without a connection.')}</T></Row>
          : <><T look="small">{failed ? t('Il manque encore des sons. Vérifie ta connexion et réessaie.', 'Some sounds are still missing. Check your connection and try again.') : t('Le texte est déjà dans ton téléphone. Ajoute les sons pour tout avoir sans connexion.', 'The text is already in your phone. Add the sounds to have everything without a connection.')}</T>
            <Button kind="line" icon="download" busy={!!load} title={load ? `${load[0]} / ${load[1]}` : t('Garder les sons', 'Keep the sounds')} onPress={keep} /></>}
      </Card>
      <T look="label">{t('Objectifs', 'Goals')}</T><Points items={l.goals} />
      {l.links.length ? <><T look="label">{t('Leçons liées', 'Related lessons')}</T>{l.links.map((n) => all.find((x) => x.n === n)).map((x) => x && <Card key={x.id} onPress={() => router.push({ pathname: '/lesson/[id]', params: { id: x.id } })}><Row><T look="label">{x.level} · {x.n}</T><T look="small" color="ink" style={{ flex: 1 }}>{x.title}</T></Row></Card>)}</> : null}
    </Screen>
  );
}

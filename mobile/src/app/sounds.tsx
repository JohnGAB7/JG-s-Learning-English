import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { View } from 'react-native';
import { Bar, Button, Card, Head, Icon, Row, Screen, T } from '../components/ui';
import { allKept, download, keptSize, lessonClips, removeKept, talkClips } from '../lib/audio';
import { lesson, topic, useIndex } from '../lib/content';
import { useT } from '../lib/i18n';
import { Level, LEVELS, useStore } from '../lib/store';
import { useTheme } from '../lib/theme';

export default function Sounds() {
  const t = useT(), c = useTheme(), lang = useStore((s) => s.lang), all = useIndex(), [busy, setBusy] = useState<Level | null>(null), [n, setN] = useState<[number, number]>([0, 1]), [failed, setFailed] = useState(false), [kept, setKept] = useState<Partial<Record<Level, boolean>>>({ A1: true }), [size, setSize] = useState(keptSize), off = useRef(false);
  const clips = (l: Level) => [...new Set([...all.lessons.filter((x) => x.level === l).flatMap((x) => lessonClips(lesson(lang, x.id)!)), ...all.topics.flatMap((x) => { const u = topic(lang, x.id)?.[l]; return u ? talkClips(u) : []; })])];
  useEffect(() => { off.current = false; return () => { off.current = true; }; }, []);
  const get = async (l: Level) => { setBusy(l); setFailed(false); off.current = false; const ids = clips(l), bad = await download(ids, (a, b) => setN([a, b || 1]), () => off.current).catch(() => 1); setBusy(null); setFailed(bad > 0); setKept((k) => ({ ...k, [l]: allKept(ids) })); setSize(keptSize()); };
  return (
    <Screen>
      <Head title={t('Sons sans connexion', 'Sounds without a connection')} onBack={() => router.back()} />
      <T look="big">{t('Pars sans connexion', 'Leave without a connection')}</T>
      <T>{t('Les textes de toutes les leçons et les sons du niveau A1 sont déjà dans l’application. Les autres sons se gardent au fur et à mesure, ou par niveau ici.', 'The text of every lesson and the A1 sounds are already in the app. Other sounds are kept as you go, or by level here.')}</T>
      {LEVELS.map((l) => <Card key={l}><Row><T look="title" style={{ width: 44 }}>{l}</T><View style={{ flex: 1 }}>{busy === l ? <><T look="small">{`${n[0]} / ${n[1]}`}</T><Bar value={n[0] / n[1]} /></> : <T look="small">{l === 'A1' ? t('Dans l’application', 'In the app') : kept[l] ? t('Sur ton téléphone', 'On your phone') : t('De préférence en Wi‑Fi', 'Better on Wi‑Fi')}</T>}</View>
        {kept[l] ? <Icon name="check-circle" color={c.good} /> : <Button kind="line" title={busy === l ? t('Arrêter', 'Stop') : t('Garder', 'Keep')} disabled={!!busy && busy !== l} onPress={() => { if (busy === l) off.current = true; else get(l); }} />}</Row></Card>)}
      {failed ? <T color="bad">{t('Il manque des sons. Vérifie ta connexion, puis recommence : rien n’est perdu.', 'Some sounds are missing. Check your connection, then try again: nothing is lost.')}</T> : null}
      {size > 0 ? <Button kind="plain" icon="trash-2" title={t(`Effacer les sons gardés (${Math.ceil(size / 1e6)} Mo)`, `Remove kept sounds (${Math.ceil(size / 1e6)} MB)`)} onPress={() => { removeKept(); setKept({ A1: true }); setSize(0); }} /> : null}
    </Screen>
  );
}

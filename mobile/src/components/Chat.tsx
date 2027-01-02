import { useEffect, useRef, useState } from 'react';
import { ScrollView, type ScrollViewInstance, View } from 'react-native';
import { play, stop, usePlaying } from '../lib/audio';
import type { Line } from '../lib/content';
import { useT } from '../lib/i18n';
import { useTheme } from '../lib/theme';
import { Recorder } from './Recorder';
import { Button, Card, IconButton, Listen, Pill, Row, T } from './ui';

function Bubble({ line, mine, hidden, on, tr, id }: { line: Line; mine: boolean; hidden?: boolean; on: boolean; tr: boolean; id: string }) {
  const c = useTheme(), t = useT();
  return (
    <View style={{ alignSelf: mine ? 'flex-end' : 'flex-start', maxWidth: '88%', gap: 3 }}>
      <T look="label" style={{ textAlign: mine ? 'right' : 'left', paddingHorizontal: 6 }}>{line.who}</T>
      <View style={{ borderRadius: 20, borderBottomRightRadius: mine ? 5 : 20, borderBottomLeftRadius: mine ? 20 : 5, padding: 14, paddingRight: 10, backgroundColor: mine ? c.goldSoft : c.card, borderWidth: on ? 2 : 1, borderColor: on ? c.gold : c.line, flexDirection: 'row', gap: 10, alignItems: 'center' }}>
        <View style={{ flexShrink: 1, gap: 4 }}>
          <T lang="en">{hidden ? t('À toi de parler…', 'Your turn to speak…') : line.en}</T>
          {line.tr && (tr || hidden) ? <T look="small">{line.tr}</T> : null}
        </View>
        {hidden ? null : <Listen id={id} say={line.say} clips={line.clips} size={36} />}
      </View>
    </View>
  );
}

/** Listen to a dialogue, or play one of its characters: the app reads the others and waits for you. */
export function Chat({ id, scene, lines, onDone, doneLabel }: { id: string; scene: string; lines: Line[]; onDone: () => void; doneLabel: string }) {
  const t = useT(), c = useTheme(), playing = usePlaying();
  const who = [...new Set(lines.map((l) => l.who))];
  const [role, setRole] = useState<string | null>(null), [at, setAt] = useState(-1), [tr, setTr] = useState(false), [seen, setSeen] = useState(false), [heard, setHeard] = useState(false);
  const scroll = useRef<ScrollViewInstance>(null), alive = useRef(true), turn = useRef(0);
  useEffect(() => { alive.current = true; return () => { alive.current = false; stop(); }; }, []);

  const listenAll = async () => {
    setAt(-1);
    const ok = await play(id + '-all', lines, { gap: 350, onItem: (i) => alive.current && setAt(i) });
    if (alive.current && ok) { setAt(-1); setHeard(true); }
  };
  // Role: reads on until the learner's next line.
  const go = async (i: number, me: string) => {
    const mine = ++turn.current;
    while (i < lines.length && lines[i].who !== me) {
      setAt(i); setSeen(false);
      if (!(await play(id + '-' + i, [lines[i]])) || !alive.current || mine !== turn.current) return;
      i++;
    }
    setAt(i); setSeen(false);
    if (i >= lines.length) setHeard(true);
  };
  const choose = (w: string | null) => { turn.current++; stop(); setRole(w); setAt(-1); setHeard(false); if (w) go(0, w); };
  const shown = role ? lines.slice(0, Math.min(lines.length, at + 1)) : lines;
  const myTurn = role !== null && at >= 0 && at < lines.length && lines[at].who === role, over = role !== null && at >= lines.length;

  return (
    <View style={{ flex: 1 }}>
      <ScrollView ref={scroll} onContentSizeChange={() => { if (role) scroll.current?.scrollToEnd({ animated: true }); }} contentContainerStyle={{ padding: 20, gap: 14, width: '100%', maxWidth: 640, alignSelf: 'center' }}>
        <Card tone="soft"><T>{scene}</T></Card>
        <T look="label">{t('Qui veux-tu être ?', 'Who do you want to be?')}</T>
        <Row style={{ flexWrap: 'wrap' }} gap={8}>
          <Pill title={t('J’écoute', 'I listen')} icon="headphones" on={role === null} onPress={() => choose(null)} />
          {who.map((w) => <Pill key={w} title={w} on={role === w} onPress={() => choose(w)} />)}
        </Row>
        {shown.map((l, i) => <Bubble key={i} id={`${id}-${i}`} line={l} mine={l.who === (role ?? who[1])} hidden={role !== null && i === at && myTurn && !seen} on={role === null ? at === i && playing === id + '-all' : at === i} tr={tr} />)}
        {over ? <Card tone="gold"><T look="strong">{t('La scène est finie.', 'The scene is over.')}</T><T>{t('Rejoue-la avec l’autre personnage, ou sans regarder le texte.', 'Play it again as the other person, or without looking at the text.')}</T></Card> : null}
      </ScrollView>
      <View style={{ padding: 20, paddingTop: 12, gap: 10, borderTopWidth: 1, borderColor: c.line }}>
        {myTurn ? <>
          <Recorder id={`${id}-${role}-${at}`} />
          <Row>
            <Button style={{ flex: 1 }} kind="line" icon={seen ? 'eye-off' : 'eye'} title={seen ? t('Cacher', 'Hide') : t('Voir ma réplique', 'See my line')} onPress={() => setSeen(!seen)} />
            <Button style={{ flex: 1 }} kind="line" icon="arrow-right" title={t('Suite', 'Next')} onPress={() => { stop(); setSeen(true); go(at + 1, role!); }} />
          </Row>
        </> : <Row>
          {lines.some((l) => l.tr) ? <IconButton tone name="globe" label={tr ? t('Cacher la traduction', 'Hide the notes') : t('Voir la traduction', 'See the notes')} onPress={() => setTr(!tr)} color={tr ? c.gold : undefined} /> : null}
          {role === null ? <Button style={{ flex: 1 }} kind={heard ? 'line' : 'main'} icon={playing === id + '-all' ? 'square' : 'play'} title={playing === id + '-all' ? t('Arrêter', 'Stop') : t('Écouter', 'Listen')} onPress={() => { if (playing === id + '-all') { stop(); setAt(-1); } else listenAll(); }} /> : null}
          {heard || over ? <Button style={{ flex: 1 }} title={doneLabel} onPress={() => { stop(); onDone(); }} /> : role === null ? <Button kind="plain" title={t('Passer', 'Skip')} onPress={() => { stop(); onDone(); }} /> : <T look="small" style={{ flex: 1 }}>{t('Écoute, ton tour arrive.', 'Listen, your turn is coming.')}</T>}
        </Row>}
      </View>
    </View>
  );
}

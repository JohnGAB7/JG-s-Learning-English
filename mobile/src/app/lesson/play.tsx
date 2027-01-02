import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useMemo, useRef, useState } from 'react';
import { BackHandler, KeyboardAvoidingView, Platform, ScrollView, type ScrollViewInstance, View } from 'react-native';
import Animated, { FadeInDown, FadeInRight, ReduceMotion } from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Chat } from '../../components/Chat';
import { Build, Can, Choice, Free, Goals, Keep, Match, Mission, Nuances, Section, Sound, Words, Write } from '../../components/Steps';
import { Bar, Button, Icon, IconButton, Listen, Ring, Row, T } from '../../components/ui';
import { sync } from '../../lib/account';
import { stop } from '../../lib/audio';
import { lesson, PARTS } from '../../lib/content';
import { bad, good } from '../../lib/feel';
import { useT } from '../../lib/i18n';
import { isQuestion, Step, steps } from '../../lib/steps';
import { finishLesson, finishPart, get, PartId, useStore } from '../../lib/store';
import { useTheme } from '../../lib/theme';
import { usePartNames } from './[id]';

export default function Play() {
  const { id, part } = useLocalSearchParams<{ id: string; part: PartId }>();
  return <Player key={`${id}-${part}`} id={id} part={part} />;
}

function Player({ id, part }: { id: string; part: PartId }) {
  const t = useT(), c = useTheme(), inset = useSafeAreaInsets(), lang = useStore((s) => s.lang), names = usePartNames();
  const l = lesson(lang, id)!;
  const first = useMemo(() => steps(l, part, t), [id, part, lang]);
  const [queue, setQueue] = useState<{ step: Step; again: boolean }[]>(() => first.map((step) => ({ step, again: false })));
  const [at, setAt] = useState(0), [value, setValue] = useState(''), [verdict, setVerdict] = useState<null | boolean>(null), [score, setScore] = useState({ ok: 0, n: 0 }), [leaving, setLeaving] = useState(false);
  const scroll = useRef<ScrollViewInstance>(null), over = at >= queue.length, now = queue[at], step = now?.step;

  useEffect(() => () => stop(), []);
  useEffect(() => { scroll.current?.scrollTo({ y: 0, animated: false }); }, [at]);
  const close = () => { if (!over && at > 0 && !leaving) setLeaving(true); else router.back(); };
  useEffect(() => { const sub = BackHandler.addEventListener('hardwareBackPress', () => { if (leaving) setLeaving(false); else close(); return true; }); return () => sub.remove(); }, [at, over, leaving]);

  const count = (ok: boolean) => { if (!now.again) setScore((x) => ({ ok: x.ok + (ok ? 1 : 0), n: x.n + 1 })); };
  const judge = (ok: boolean) => {
    setVerdict(ok); (ok ? good : bad)();
    if (!ok && !now.again) setQueue((q) => [...q, { step: now.step, again: true }]);          // missed questions come back once, at the end
  };
  const check = () => { if (step.kind === 'choice' || step.kind === 'tiles' || step.kind === 'text') judge(step.test(value)); };
  const next = () => {
    stop();
    let total = score;
    if (verdict !== null && !now.again) { total = { ok: score.ok + (verdict ? 1 : 0), n: score.n + 1 }; count(verdict); }
    if (step.kind === 'match' && value) { const ok = Number(value.slice(3)) <= 1; total = { ok: score.ok + (ok ? 1 : 0), n: score.n + 1 }; count(ok); }
    if (at + 1 >= queue.length) { finishPart(id, part, total); if (PARTS.every((p) => get().parts[id]?.[p])) finishLesson(id); sync(); }
    setValue(''); setVerdict(null); setAt(at + 1);
  };
  const mineToo = () => { setVerdict(true); setQueue((q) => q.slice(0, -1)); };                 // another right answer than the one in the key

  const bar = (
    <Row style={{ paddingTop: inset.top + 8, paddingHorizontal: 12, paddingBottom: 8 }} gap={8}>
      <IconButton name="x" label={t('Fermer', 'Close')} onPress={close} /><Bar value={at / queue.length} /><T look="label" style={{ minWidth: 44, textAlign: 'right', marginRight: 8 }}>{`${Math.min(at + 1, queue.length)}/${queue.length}`}</T>
    </Row>
  );
  const foot = { paddingHorizontal: 20, paddingTop: 14, paddingBottom: inset.bottom + 14, gap: 12 };

  if (over) {
    const order = PARTS.slice(PARTS.indexOf(part) + 1), after = [...order, ...PARTS].find((p) => !get().parts[id]?.[p]), whole = !after, v = score.n ? score.ok / score.n : 1;
    return (
      <View style={{ flex: 1, backgroundColor: c.bg, paddingTop: inset.top }}>
        <Animated.View entering={FadeInDown.reduceMotion(ReduceMotion.System)} style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 16, padding: 28 }}>
          <Ring size={150} value={v} color={c.good}>{score.n ? <T look="big">{`${score.ok}/${score.n}`}</T> : <Icon name="check" size={56} color={c.good} />}</Ring>
          <T look="big" center>{whole ? t('Leçon terminée', 'Lesson finished') : t(`« ${names[part][0]} » : c’est fait`, `“${names[part][0]}”: done`)}</T>
          <T center>{whole ? t('Ses mots reviendront dans tes révisions.', 'Its words will come back in your reviews.') : score.n && v < 0.7 ? t('Tu peux refaire cette partie quand tu veux : les mêmes points reviennent.', 'You can do this part again at any time: the same points come back.') : t('Continue sur ta lancée, ou reviens plus tard.', 'Keep going, or come back later.')}</T>
        </Animated.View>
        <View style={foot}>
          {after ? <Button title={t(`Suite : ${names[after][0]}`, `Next: ${names[after][0]}`)} onPress={() => router.replace({ pathname: '/lesson/play', params: { id, part: after } })} /> : null}
          <Button kind={after ? 'plain' : 'main'} title={t('Revenir à la leçon', 'Back to the lesson')} onPress={() => router.back()} />
        </View>
      </View>
    );
  }

  const key = `${id}-${part}-${at}`, locked = verdict !== null, asked = isQuestion(step);
  if (step.kind === 'dialogue') return <View style={{ flex: 1, backgroundColor: c.bg, paddingBottom: inset.bottom }}>{bar}<Chat id={key} scene={step.scene} lines={step.lines} onDone={next} doneLabel={t('Terminer', 'Finish')} /></View>;
  const why = step.kind === 'choice' ? step.why : step.kind === 'tiles' ? step.tr : undefined;
  return (
    <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : 'height'} style={{ flex: 1, backgroundColor: c.bg }}>
      {bar}
      <ScrollView ref={scroll} keyboardShouldPersistTaps="handled" contentContainerStyle={{ padding: 20, paddingTop: 12, flexGrow: 1, width: '100%', maxWidth: 640, alignSelf: 'center' }}>
        <Animated.View key={key} entering={FadeInRight.duration(220).reduceMotion(ReduceMotion.System)} style={{ gap: 18 }}>
          {now.again ? <T look="label" color="goldInk">{t('On y revient', 'One more try')}</T> : null}
          {step.kind === 'goals' ? <Goals step={step} /> : step.kind === 'section' ? <Section step={step} id={key} /> : step.kind === 'sound' ? <Sound step={step} /> : step.kind === 'nuances' ? <Nuances step={step} />
            : step.kind === 'words' ? <Words words={step.words} id={key} /> : step.kind === 'keep' ? <Keep step={step} /> : step.kind === 'mission' ? <Mission step={step} id={key} /> : step.kind === 'can' ? <Can items={step.can} homework={step.homework} />
            : step.kind === 'choice' ? <Choice step={step} value={value} setValue={setValue} locked={locked} /> : step.kind === 'tiles' ? <Build step={step} id={key} value={value} setValue={setValue} locked={locked} />
            : step.kind === 'text' ? <Write step={step} value={value} setValue={setValue} locked={locked} onSubmit={check} /> : step.kind === 'match' ? <Match step={step} value={value} setValue={setValue} locked={locked} /> : <Free brief={step.brief} model={step.model} id={step.id} />}
        </Animated.View>
      </ScrollView>
      {leaving ? (
        <View style={[foot, { backgroundColor: c.goldSoft }]}><T look="strong">{t('Quitter cette partie ? Elle recommencera au début.', 'Leave this part? It will start again from the beginning.')}</T><Row><Button style={{ flex: 1 }} kind="line" title={t('Quitter', 'Leave')} onPress={() => router.back()} /><Button style={{ flex: 1 }} title={t('Rester', 'Stay')} onPress={() => setLeaving(false)} /></Row></View>
      ) : locked && 'answer' in step ? (
        <Animated.View entering={FadeInDown.duration(180).reduceMotion(ReduceMotion.System)} accessibilityLiveRegion="polite" style={[foot, { backgroundColor: verdict ? c.goodSoft : c.badSoft }]}>
          <Row><Icon name={verdict ? 'check-circle' : 'rotate-ccw'} color={verdict ? c.good : c.bad} /><T look="strong" color={verdict ? 'good' : 'bad'} style={{ flex: 1 }}>{verdict ? t('Exact', 'Correct') : t('Pas encore', 'Not yet')}</T>{step.kind === 'tiles' && step.sound ? <Listen id={key} say={step.sound.say} clips={step.sound.clips} size={38} /> : null}</Row>
          {!verdict || step.kind === 'tiles' ? <T look="strong" lang="en" color="ink">{step.answer}</T> : null}
          {why ? <T look="small" color="text">{why}</T> : null}
          <Button title={t('Continuer', 'Continue')} onPress={next} />
          {!verdict && (step.kind === 'text' || (step.kind === 'tiles' && !step.sound)) && value.trim() && !now.again ? <Button kind="plain" title={t('La mienne est juste aussi', 'Mine is right too')} onPress={mineToo} /> : null}
        </Animated.View>
      ) : (
        <View style={foot}>{asked && step.kind !== 'match' ? <Button title={t('Vérifier', 'Check')} disabled={!value.trim()} onPress={check} /> : <Button title={at + 1 >= queue.length ? t('Terminer', 'Finish') : t('Continuer', 'Continue')} disabled={step.kind === 'match' && !value} onPress={next} />}</View>
      )}
    </KeyboardAvoidingView>
  );
}

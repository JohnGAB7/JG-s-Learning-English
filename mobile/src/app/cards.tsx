import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Pressable, View } from 'react-native';
import { Gesture, GestureDetector } from 'react-native-gesture-handler';
import Animated, { interpolate, runOnJS, useAnimatedStyle, useSharedValue, withSpring, withTiming } from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Bar, Button, Icon, IconButton, Listen, Ring, Row, T } from '../components/ui';
import { stop } from '../lib/audio';
import { bad, good, tick } from '../lib/feel';
import { useT } from '../lib/i18n';
import { Card as WordCard, mark, session } from '../lib/review';
import { countActivity, get } from '../lib/store';
import { useTheme } from '../lib/theme';

export default function Cards() {
  const t = useT(), c = useTheme(), inset = useSafeAreaInsets();
  const [queue, setQueue] = useState<WordCard[]>(() => session(get().lang)), [turned, setTurned] = useState(false), [seen, setSeen] = useState(0), [known, setKnown] = useState(0), all = useRef(queue.length);
  const x = useSharedValue(0), card = queue[0];
  useEffect(() => () => stop(), []);
  const answer = (ok: boolean) => {
    if (!card) return;
    stop(); (ok ? good : bad)(); mark(card.w, ok); setSeen((n) => n + 1); if (ok) setKnown((n) => n + 1);
    const rest = queue.slice(1);
    if (!ok) rest.splice(Math.min(4, rest.length), 0, card);           // comes back a little later, like on the site
    if (!rest.length) countActivity();
    setTurned(false); setQueue(rest); x.value = 0;
  };
  const swipe = Gesture.Pan().enabled(turned).activeOffsetX([-15, 15]).onUpdate((e) => { x.value = e.translationX; }).onEnd((e) => {
    if (Math.abs(e.translationX) > 110) x.value = withTiming(Math.sign(e.translationX) * 600, { duration: 160 }, () => runOnJS(answer)(e.translationX > 0));
    else x.value = withSpring(0);
  });
  const moving = useAnimatedStyle(() => ({ transform: [{ translateX: x.value }, { rotate: `${interpolate(x.value, [-300, 300], [-8, 8])}deg` }] }));
  const bar = <Row style={{ paddingTop: inset.top + 8, paddingHorizontal: 12, paddingBottom: 8 }}><IconButton name="x" label={t('Fermer', 'Close')} onPress={() => router.back()} /><Bar value={all.current ? 1 - queue.length / all.current : 1} /><View style={{ width: 16 }} /></Row>;
  if (!card) return (
    <View style={{ flex: 1, backgroundColor: c.bg }}>{bar}
      <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 16, padding: 28 }}><Ring size={150} value={seen ? known / seen : 1} color={c.good}>{seen ? <T look="big">{`${known}/${seen}`}</T> : <Icon name="check" size={52} color={c.good} />}</Ring><T look="big" center>{seen ? t('Révision terminée', 'Review finished') : t('Rien à revoir', 'Nothing to review')}</T><T center>{t('Chaque mot reviendra quand tu risques de l’oublier.', 'Each word will return when you are about to forget it.')}</T></View>
      <View style={{ padding: 20, paddingBottom: inset.bottom + 14 }}><Button title={t('Fermer', 'Close')} onPress={() => router.back()} /></View>
    </View>);
  return (
    <View style={{ flex: 1, backgroundColor: c.bg }}>{bar}
      <View style={{ flex: 1, padding: 20, width: '100%', maxWidth: 560, alignSelf: 'center' }}>
        <GestureDetector gesture={swipe}>
          <Animated.View style={[{ flex: 1 }, moving]}>
            <Pressable accessibilityRole="button" accessibilityLabel={turned ? undefined : t('Retourner la carte', 'Turn the card')} onPress={() => { tick(); setTurned(true); }} disabled={turned} style={{ flex: 1, borderRadius: 28, backgroundColor: c.card, borderWidth: 1, borderColor: c.line, padding: 26, alignItems: 'center', justifyContent: 'center', gap: 18 }}>
              <T look="big" center lang="en" style={{ fontSize: 36, lineHeight: 44 }}>{card.w}</T>
              <Listen id={`card-${card.w}`} say={card.say ?? card.w} clips={card.clips} size={56} />
              {turned ? <><View style={{ width: 50, height: 3, borderRadius: 2, backgroundColor: c.gold }} /><T look="head" center>{card.def}</T><T center lang="en">{card.ex}</T>{card.trap ? <T look="small" center color="bad">{card.trap}</T> : null}</> : <T look="small" center>{t('Cherche le sens, puis touche la carte.', 'Think of the meaning, then touch the card.')}</T>}
            </Pressable>
          </Animated.View>
        </GestureDetector>
      </View>
      <View style={{ padding: 20, paddingTop: 0, paddingBottom: inset.bottom + 14, gap: 10 }}>
        {turned ? <><Row><Button style={{ flex: 1 }} kind="line" icon="rotate-ccw" title={t('À revoir', 'Again')} onPress={() => answer(false)} /><Button style={{ flex: 1 }} icon="check" title={t('Je savais', 'I knew it')} onPress={() => answer(true)} /></Row><T look="small" center>{t('Ou fais glisser la carte : à droite si tu savais.', 'Or swipe the card: right if you knew it.')}</T></> : <Button title={t('Voir la réponse', 'See the answer')} onPress={() => setTurned(true)} />}
      </View>
    </View>
  );
}

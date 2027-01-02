import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Linking, useWindowDimensions, View } from 'react-native';
import { Button, Head, Screen, T } from '../../components/ui';
import { Player } from '../../components/Player';
import { lesson } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { useStore } from '../../lib/store';
import { useVideos } from '../../lib/videos';

export default function Video() {
  const { id } = useLocalSearchParams<{ id: string }>(), t = useT(), lang = useStore((s) => s.lang), video = useVideos()[id], l = lesson(lang, id);
  const width = Math.min(useWindowDimensions().width, 640), [failed, setFailed] = useState(false), [go, setGo] = useState(0);
  if (!l || !video) return <Screen><Head onBack={() => router.back()} /><T>{t('Cette vidéo n’est pas encore sortie.', 'This video is not out yet.')}</T></Screen>;
  return (
    <Screen>
      <Head title={`${l.level} · ${t('leçon', 'lesson')} ${l.n}`} onBack={() => router.back()} />
      <View style={{ marginHorizontal: -20, width, height: Math.round(width * 9 / 16), backgroundColor: '#000' }}>
        {failed ? <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', padding: 20, gap: 8 }}><T center color="#F7F5EF">{t('La vidéo demande une connexion.', 'The video needs a connection.')}</T><Button kind="gold" title={t('Réessayer', 'Try again')} onPress={() => { setFailed(false); setGo(go + 1); }} /></View>
          : <Player key={go} video={video} lang={lang} onFail={() => setFailed(true)} />}
      </View>
      <T look="title">{l.title}</T>
      <T>{t('La vidéo est en anglais. Les sous-titres s’activent dans le lecteur.', 'The video is in English. Turn on subtitles in the player.')}</T>
      <Button title={t('Ouvrir la leçon', 'Open the lesson')} icon="book-open" onPress={() => router.push({ pathname: '/lesson/[id]', params: { id } })} />
      <Button kind="gold" icon="bell" title={t('S’abonner à la chaîne', 'Subscribe to the channel')} onPress={() => Linking.openURL('https://www.youtube.com/@JGsLearningEnglish?sub_confirmation=1').catch(() => {})} />
      <Button kind="line" icon="external-link" title={t('Voir sur YouTube', 'Watch on YouTube')} onPress={() => Linking.openURL(`https://www.youtube.com/watch?v=${video}`).catch(() => {})} />
    </Screen>
  );
}

import { RecordingPresets, requestRecordingPermissionsAsync, setAudioModeAsync, useAudioRecorder } from 'expo-audio';
import { File } from 'expo-file-system';
import { useEffect, useRef, useState } from 'react';
import { Platform, View } from 'react-native';
import { playFile, quietMode, stop, usePlaying } from '../lib/audio';
import { useT } from '../lib/i18n';
import { Button, T } from './ui';

const erase = (uri: string | null) => { if (uri && Platform.OS !== 'web') try { const f = new File(uri); if (f.exists) f.delete(); } catch { /* already gone */ } };

/** Records the learner's voice and plays it back. The file is erased at the next recording, or when the screen closes. */
export function Recorder({ id, onDone }: { id: string; onDone?: () => void }) {
  const t = useT(), rec = useAudioRecorder(RecordingPresets.HIGH_QUALITY), playing = usePlaying();
  const [on, setOn] = useState(false), [uri, setUri] = useState<string | null>(null), [refused, setRefused] = useState(false);
  const live = useRef(false), timer = useRef<ReturnType<typeof setTimeout>>(undefined), file = useRef<string | null>(null);
  useEffect(() => { setUri(null); return () => { erase(file.current); file.current = null; }; }, [id]);
  useEffect(() => () => { clearTimeout(timer.current); if (live.current) { live.current = false; quietMode(); } }, []);
  const end = async () => {
    if (!live.current) return;
    live.current = false; clearTimeout(timer.current); setOn(false);
    await rec.stop(); await quietMode();
    file.current = rec.uri; setUri(rec.uri); onDone?.();
  };
  const start = async () => {
    stop(); erase(file.current); file.current = null; setUri(null);
    if (!(await requestRecordingPermissionsAsync()).granted) { setRefused(true); return; }
    setRefused(false);
    await setAudioModeAsync({ allowsRecording: true, playsInSilentMode: true });
    await rec.prepareToRecordAsync(); rec.record();
    live.current = true; setOn(true); timer.current = setTimeout(end, 120000);
  };
  const key = 'me-' + id;
  return (
    <View style={{ gap: 10 }}>
      <Button kind={on ? 'gold' : 'main'} icon={on ? 'square' : 'mic'} title={on ? t('J’ai fini', 'I have finished') : uri ? t('Recommencer', 'Record again') : t('Parler', 'Speak')} onPress={on ? end : start} />
      {uri && !on ? <Button kind="line" icon={playing === key ? 'square' : 'play'} title={playing === key ? t('Arrêter', 'Stop') : t('Me réécouter', 'Listen to myself')} onPress={() => (playing === key ? stop() : playFile(key, uri))} /> : null}
      {refused ? <T look="small" color="bad">{t('Le micro est bloqué. Autorise-le dans les réglages du téléphone, ou parle sans t’enregistrer.', 'The microphone is blocked. Allow it in the phone settings, or speak without recording.')}</T> : null}
    </View>
  );
}

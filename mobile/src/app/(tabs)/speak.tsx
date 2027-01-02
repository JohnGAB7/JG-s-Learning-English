import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, View } from 'react-native';
import { Card, Icon, Pill, Row, Screen, T } from '../../components/ui';
import { useIndex } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { Level, LEVELS, useStore } from '../../lib/store';
import { useTheme } from '../../lib/theme';

export default function Speak() {
  const t = useT(), c = useTheme(), { level: own, talks } = useStore((s) => s), [level, setLevel] = useState<Level>(own), { universes, topics } = useIndex(), [open, setOpen] = useState(universes[0].id);
  return (
    <Screen>
      <T look="big">{t('Parler', 'Speak')}</T><T>{t('Choisis une situation. Joue un personnage, l’application te répond.', 'Choose a situation. Play one person, the app answers you.')}</T>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>{LEVELS.map((l) => <Pill key={l} title={l} on={l === level} onPress={() => setLevel(l)} />)}</ScrollView>
      {universes.map((u) => {
        const mine = topics.filter((x) => x.universe === u.id && x.levels.includes(level)), on = open === u.id, n = mine.filter((x) => talks[`${x.id}-${level.toLowerCase()}`]).length;
        return (
          <View key={u.id} style={{ gap: 10 }}>
            <Card onPress={() => setOpen(on ? '' : u.id)} tone={on ? 'soft' : undefined}><Row><View style={{ flex: 1 }}><T look="head">{u.title}</T><T look="small">{n ? t(`${n} sur ${mine.length} terminés`, `${n} of ${mine.length} finished`) : t(`${mine.length} situations`, `${mine.length} situations`)}</T></View><Icon name={on ? 'chevron-up' : 'chevron-down'} /></Row></Card>
            {on ? mine.map((x) => <Card key={x.id} style={{ marginLeft: 12 }} onPress={() => router.push({ pathname: '/talk/[topic]', params: { topic: x.id, level } })}><Row><View style={{ flex: 1 }}><T look="strong" color="ink">{x.title}</T><T look="small" numberOfLines={2}>{x.about}</T></View>{talks[`${x.id}-${level.toLowerCase()}`] ? <Icon name="check-circle" color={c.good} /> : <Icon name="chevron-right" />}</Row></Card>) : null}
          </View>);
      })}
    </Screen>
  );
}

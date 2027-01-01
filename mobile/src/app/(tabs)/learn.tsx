import { router } from 'expo-router';
import { useMemo, useState } from 'react';
import { FlatList, Pressable, ScrollView, TextInput, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Bar, Icon, Pill, Ring, Row, T } from '../../components/ui';
import { LEVEL_NAME, nextLesson, PARTS, useIndex } from '../../lib/content';
import { useT } from '../../lib/i18n';
import { Level, LEVELS, useStore } from '../../lib/store';
import { SANS, useTheme } from '../../lib/theme';

const flat = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/’/g, "'").toLowerCase();
export default function Learn() {
  const t = useT(), c = useTheme(), inset = useSafeAreaInsets(), s = useStore((x) => x), all = useIndex().lessons;
  const [level, setLevel] = useState<Level>(s.level), [q, setQ] = useState('');
  const list = useMemo(() => (q.trim() ? all.filter((l) => flat(`${l.n} ${l.title} ${l.goal} ${l.words.join(' ')}`).includes(flat(q.trim()))) : all.filter((l) => l.level === level)), [all, level, q]);
  const own = all.filter((l) => l.level === level), done = own.filter((l) => s.lessons[l.id]).length, next = nextLesson(s, all).id;
  return (
    <FlatList data={list} keyExtractor={(l) => l.id} keyboardShouldPersistTaps="handled" initialNumToRender={12}
      contentContainerStyle={{ padding: 20, paddingTop: inset.top + 16, width: '100%', maxWidth: 640, alignSelf: 'center' }}
      ListHeaderComponent={<View style={{ gap: 14, marginBottom: 18 }}>
        <T look="big">{t('Leçons', 'Lessons')}</T>
        <Row style={{ backgroundColor: c.card, borderRadius: 16, borderWidth: 1, borderColor: c.line, paddingHorizontal: 14 }}><Icon name="search" color={c.muted} /><TextInput value={q} onChangeText={setQ} placeholder={t('Chercher un point ou un mot', 'Search a topic or a word')} placeholderTextColor={c.muted} accessibilityLabel={t('Chercher', 'Search')} style={{ flex: 1, minWidth: 0, height: 50, fontFamily: SANS, fontSize: 16, color: c.ink }} /></Row>
        {q.trim() ? <T look="small">{t(`${list.length} leçon(s)`, `${list.length} lesson(s)`)}</T> : <>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>{LEVELS.map((l) => <Pill key={l} title={l} on={l === level} onPress={() => setLevel(l)} />)}</ScrollView>
          <T look="head">{t(...LEVEL_NAME[level])}</T>
          <Row><Bar value={done / own.length} /><T look="label">{`${done} / ${own.length}`}</T></Row>
        </>}
      </View>}
      renderItem={({ item: l, index: i }) => {
        const ok = !!s.lessons[l.id], parts = PARTS.filter((p) => s.parts[l.id]?.[p]).length, now = l.id === next;
        return (
          <Pressable accessibilityRole="button" accessibilityLabel={`${l.level} ${l.n}. ${l.title}`} onPress={() => router.push({ pathname: '/lesson/[id]', params: { id: l.id } })} style={{ flexDirection: 'row', gap: 14 }}>
            <View style={{ width: 50, alignItems: 'center' }}>
              <Ring size={50} value={ok ? 1 : parts / PARTS.length} color={ok ? c.good : c.gold}><View style={{ width: 34, height: 34, borderRadius: 17, alignItems: 'center', justifyContent: 'center', backgroundColor: ok ? c.good : now ? c.gold : 'transparent' }}>{ok ? <Icon name="check" size={18} color={c.bg} /> : <T look="label" color={now ? '#12211F' : 'ink'}>{l.n}</T>}</View></Ring>
              {i < list.length - 1 ? <View style={{ width: 2, flex: 1, minHeight: 18, backgroundColor: ok ? c.good : c.line }} /> : null}
            </View>
            <View style={{ flex: 1, paddingBottom: 22, paddingTop: 3 }}>{q.trim() ? <T look="label">{l.level}</T> : null}<T look="strong" color="ink">{l.title}</T><T look="small" numberOfLines={2}>{l.goal}</T></View>
          </Pressable>);
      }} />
  );
}

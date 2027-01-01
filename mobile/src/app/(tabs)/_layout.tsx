import { Tabs } from 'expo-router';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Icon, IconName } from '../../components/ui';
import { useT } from '../../lib/i18n';
import { SEMI, useTheme } from '../../lib/theme';

export default function TabLayout() {
  const c = useTheme(), t = useT(), inset = useSafeAreaInsets();
  const tab = (name: string, title: string, icon: IconName) => <Tabs.Screen name={name} options={{ title, tabBarIcon: ({ color }) => <Icon name={icon} color={color as string} size={23} /> }} />;
  return (
    <Tabs screenOptions={{ headerShown: false, tabBarActiveTintColor: c.ink, tabBarInactiveTintColor: c.muted, tabBarLabelStyle: { fontFamily: SEMI, fontSize: 12 }, tabBarStyle: { backgroundColor: c.card, borderTopColor: c.line, height: 64 + inset.bottom, paddingTop: 6 }, sceneStyle: { backgroundColor: c.bg } }}>
      {tab('index', t('Aujourd’hui', 'Today'), 'sun')}
      {tab('learn', t('Leçons', 'Lessons'), 'book-open')}
      {tab('speak', t('Parler', 'Speak'), 'message-circle')}
      {tab('words', t('Mes mots', 'My words'), 'layers')}
      {tab('me', t('Moi', 'Me'), 'user')}
    </Tabs>
  );
}

import { Inter_400Regular, Inter_600SemiBold } from '@expo-google-fonts/inter';
import { SourceSerif4_600SemiBold } from '@expo-google-fonts/source-serif-4';
import { useFonts } from 'expo-font';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useEffect } from 'react';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { sync } from '../lib/account';
import { quietMode } from '../lib/audio';
import { useStore } from '../lib/store';
import { refreshContent } from '../lib/updates';
import { useTheme } from '../lib/theme';
import { refreshVideos } from '../lib/videos';

SplashScreen.preventAutoHideAsync();

export default function Layout() {
  const c = useTheme(), ready = useStore((s) => s.ready);
  const [fonts, failed] = useFonts({ Inter_400Regular, Inter_600SemiBold, SourceSerif4_600SemiBold });
  useEffect(() => { quietMode().catch(() => {}); sync(); refreshVideos(); refreshContent(); }, []);
  useEffect(() => { if (fonts || failed) SplashScreen.hideAsync(); }, [fonts, failed]);
  if (!fonts && !failed) return null;
  return (
    <GestureHandlerRootView style={{ flex: 1, backgroundColor: c.bg }}>
      <StatusBar style={c.dark ? 'light' : 'dark'} />
      <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: c.bg } }}>
        <Stack.Protected guard={!ready}><Stack.Screen name="welcome" /></Stack.Protected>
        <Stack.Protected guard={ready}>
          <Stack.Screen name="(tabs)" />
          <Stack.Screen name="lesson/[id]" />
          <Stack.Screen name="lesson/play" options={{ animation: 'slide_from_bottom', gestureEnabled: false }} />
          <Stack.Screen name="sheet/[id]" />
          <Stack.Screen name="video/[id]" />
          <Stack.Screen name="talk/[topic]" />
          <Stack.Screen name="talk/play" options={{ animation: 'slide_from_bottom', gestureEnabled: false }} />
          <Stack.Screen name="cards" options={{ animation: 'slide_from_bottom' }} />
          <Stack.Screen name="account" />
          <Stack.Screen name="sounds" />
          <Stack.Screen name="privacy" />
        </Stack.Protected>
      </Stack>
    </GestureHandlerRootView>
  );
}

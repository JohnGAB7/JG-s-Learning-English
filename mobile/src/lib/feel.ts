import * as Haptics from 'expo-haptics';
import { Platform } from 'react-native';
const go = (f: () => Promise<void>) => { if (Platform.OS !== 'web') f().catch(() => {}); };
export const tick = () => go(() => Haptics.selectionAsync());
export const good = () => go(() => Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success));
export const bad = () => go(() => Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning));

// One reminder a day, made by the phone itself. No server, no tracking.
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';
import { t } from './i18n';
import { set } from './store';

if (Platform.OS !== 'web') Notifications.setNotificationHandler({ handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: false }) });

/** Returns false when the phone refuses notifications. */
export async function setReminder(time: string | null): Promise<boolean> {
  if (Platform.OS === 'web') { set({ reminder: time }); return true; }
  await Notifications.cancelAllScheduledNotificationsAsync();
  if (!time) { set({ reminder: null }); return true; }
  if (Platform.OS === 'android') await Notifications.setNotificationChannelAsync('daily', { name: t('Rappel quotidien', 'Daily reminder'), importance: Notifications.AndroidImportance.DEFAULT });
  const allowed = (await Notifications.getPermissionsAsync()).granted || (await Notifications.requestPermissionsAsync()).granted;
  if (!allowed) { set({ reminder: null }); return false; }
  const [hour, minute] = time.split(':').map(Number);
  await Notifications.scheduleNotificationAsync({
    content: { title: t('Ton anglais du jour', 'Your English for today'), body: t('Quelques minutes suffisent : une leçon, un dialogue ou tes mots.', 'A few minutes are enough: a lesson, a dialogue or your words.') },
    trigger: { type: Notifications.SchedulableTriggerInputTypes.DAILY, hour, minute, channelId: 'daily' },
  });
  set({ reminder: time });
  return true;
}

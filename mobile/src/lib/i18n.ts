import { useCallback } from 'react';
import { get, useStore } from './store';
/** Every text is written in French and in English, side by side: t('Bonjour', 'Hello'). */
export const t = (fr: string, en: string) => (get().lang === 'fr' ? fr : en);
export function useT() {
  const lang = useStore((s) => s.lang);
  return useCallback((fr: string, en: string) => (lang === 'fr' ? fr : en), [lang]);
}

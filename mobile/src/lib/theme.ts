// Colours of tools/palette.css, for a phone: light and dark.
import { useColorScheme } from 'react-native';
import { useStore } from './store';

const light = {
  dark: false, bg: '#F7F5EF', card: '#FFFEFA', soft: '#EFEBE1', line: '#E3DFD3', ink: '#173A36', text: '#292D2B', muted: '#5D635D',
  main: '#173A36', onMain: '#F7F5EF', teal: '#315C57', gold: '#C9A96E', goldSoft: '#F3EBD9', goldInk: '#6F5520', sage: '#A8B8A2', sageSoft: '#E6ECE2',
  good: '#2F6B4F', goodSoft: '#E1EEE4', bad: '#9A4A32', badSoft: '#F6E5DD',
};
const dark: typeof light = {
  dark: true, bg: '#0F1F1D', card: '#172B28', soft: '#1E3531', line: '#2A4540', ink: '#F7F5EF', text: '#E4E7E0', muted: '#A9B5AC',
  main: '#D9BF8C', onMain: '#12211F', teal: '#9CC3BB', gold: '#D9BF8C', goldSoft: '#33301F', goldInk: '#E6D2A6', sage: '#7F9580', sageSoft: '#223B35',
  good: '#8FCBA8', goodSoft: '#1C3A2C', bad: '#E3A58E', badSoft: '#40281F',
};
export type Theme = typeof light;
export function useTheme(): Theme {
  const phone = useColorScheme(), choice = useStore((s) => s.theme);
  return (choice === 'auto' ? phone : choice) === 'dark' ? dark : light;
}
export const SERIF = 'SourceSerif4_600SemiBold';
export const SANS = 'Inter_400Regular';
export const SEMI = 'Inter_600SemiBold';
/** The summary sheets keep the deep green and gold of the printed ones, in light and in dark. */
export const SHEET = { bg: '#123A31', box: '#1D473D', deep: '#0C2A23', text: '#F6F1E6', soft: '#CFD8CF', gold: '#D9B862', bad: '#FF9C9E', good: '#8DD3A0' };

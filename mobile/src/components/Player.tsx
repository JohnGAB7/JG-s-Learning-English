import { Linking } from 'react-native';
import { WebView } from 'react-native-webview';
import { embed } from '../lib/embed';

/**
 * YouTube's own player. It never starts by itself: YouTube does not count a view that was started automatically.
 * The address of the page is the app's ID, as YouTube asks of Android apps; without it the player shows error 153.
 */
const HOME = 'https://com.jgslearningenglish.app';
export function Player({ video, lang, onFail }: { video: string; lang: string; onFail: () => void }) {
  const html = `<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="strict-origin-when-cross-origin"><style>html,body{margin:0;height:100%;background:#000}iframe{border:0;width:100%;height:100%;display:block}</style><iframe src="${embed(video, lang)}" allow="encrypted-media; fullscreen; picture-in-picture" allowfullscreen></iframe>`;
  const out = (url: string) => { if (/^https:\/\//.test(url)) Linking.openURL(url).catch(() => {}); };
  return <WebView source={{ html, baseUrl: HOME }} style={{ flex: 1, backgroundColor: '#000' }} allowsFullscreenVideo mediaPlaybackRequiresUserAction domStorageEnabled scrollEnabled={false} onError={onFail}
    onShouldStartLoadWithRequest={(r) => { if (r.url.startsWith(HOME) || r.url.startsWith('about:') || r.isTopFrame === false) return true; out(r.url); return false; }} onOpenWindow={(e) => out(e.nativeEvent.targetUrl)} />;
}

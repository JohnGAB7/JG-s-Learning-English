import { createElement } from 'react';
import { embed } from '../lib/embed';
/** Preview in a browser only. */
export const Player = ({ video, lang }: { video: string; lang: string; onFail: () => void }) => createElement('iframe', { src: embed(video, lang), style: { border: 0, width: '100%', height: '100%' }, allowFullScreen: true });

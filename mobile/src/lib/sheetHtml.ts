import type { Lesson } from './content';
import type { Lang } from './store';

type Parts = { formula: string; keep: string[]; mistakes: { wrong: string; right: string }[]; brief: string; items: [string, string][] };
const e = (x: string) => x.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** One A4 page with the look of the printed sheets (tools/fiches_lecons.py). The text size is worked out here because the phone's PDF maker runs no script. */
export function sheetHtml(l: Lesson, f: Parts, lang: Lang, logo: string): string {
  const t = (fr: string, en: string) => (lang === 'fr' ? fr : en);
  const answers = f.items.map(([, a], i) => `${i + 1}. ${a}`).join(' · ');
  const lines = (x: string, size: number, width: number) => Math.ceil((x.length * size * 0.56) / width);
  const height = (s: number) => 50 + lines(l.title, s * 1.75, 500) * s * 2.1 + lines(f.formula, s, 450) * s * 1.5 + s * 11
    + f.keep.reduce((n, x) => n + lines(x, s, 470) * s * 1.45 + s * 0.35, 0) + f.mistakes.reduce((n, m) => n + (lines(m.wrong, s, 440) + lines(m.right, s * 1.06, 440)) * s * 1.45 + s * 0.5, 0)
    + lines(f.brief, s, 450) * s * 1.45 + f.items.reduce((n, [q]) => n + lines(q, s, 440) * s * 1.45, 0) + lines(answers, s * 0.88, 450) * s * 1.35;
  let s = 15;
  while (height(s) > 700 && s > 7) s -= 0.25;
  return `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>${e(l.title)}</title><style>
@page{size:595pt 842pt;margin:0}*{box-sizing:border-box;margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{width:595pt}body{font-family:sans-serif;color:#F6F1E6;font-size:${s}pt;line-height:1.42}
.p{position:relative;width:595pt;height:840pt;overflow:hidden;background:#123A31;padding:36pt 40pt 0}
.tag{display:inline-block;background:#C9A24A;color:#0d2f27;font-weight:bold;font-size:12pt;border-radius:20pt;padding:5pt 14pt}.date{float:right;color:#cfd8cf;font-size:11pt;margin-top:6pt}
h1{font-family:serif;font-size:1.75em;line-height:1.16;margin-top:.7em}h2{color:#D9B862;font-size:.85em;margin-top:1em}
.f{margin-top:.8em;background:#1D473D;border-left:4pt solid #C9A24A;border-radius:8pt;padding:.6em .9em;font-family:serif}
ul{margin:.3em 0 0 1.1em}li{margin-top:.3em}.m{margin-top:.5em;background:#0C2A23;border-radius:8pt;padding:.3em .9em .7em}.m p{padding-left:1.5em;text-indent:-1.5em}.m p:nth-child(odd){margin-top:.45em;color:#cfd8cf}.x{color:#FF9C9E}.v{color:#8DD3A0}i{font-style:normal;display:inline-block;width:1.5em;text-indent:0}
.q{margin-top:1em;border:1.2pt dashed #C9A24A;border-radius:8pt;padding:.6em .9em}.q b{color:#D9B862}.q ol{margin-left:1.3em}.r{margin-top:.5em;font-size:.88em;color:#cfd8cf}
.b{position:absolute;left:0;right:0;bottom:0;height:66pt;background:#0A241E;border-top:1.5pt solid #C9A24A;padding:10pt 40pt}.b img{float:left;width:44pt;height:44pt;margin-right:14pt;border-radius:22pt}.b strong{display:block;font-size:13pt;padding-top:3pt}.b span{font-size:10pt;color:#cfd8cf}
</style></head><body><div class="p"><div class="z"><span class="tag">${l.level} · ${t('Leçon', 'Lesson')} ${l.n}</span><span class="date">${t('Fiche résumé', 'Summary sheet')}</span>
<h1>${e(l.title)}</h1><div class="f">${e(f.formula)}</div><h2>${t('L’essentiel', 'Key points')}</h2><ul>${f.keep.map((x) => `<li>${e(x)}</li>`).join('')}</ul>
<h2>${t('Ne dis pas / Dis', 'Don’t say / Say')}</h2><div class="m">${f.mistakes.map((m) => `<p><i class="x">✕</i>${e(m.wrong)}</p><p><i class="v">✓</i><b>${e(m.right)}</b></p>`).join('')}</div>
<div class="q"><b>${t('À toi :', 'Your turn:')}</b> ${e(f.brief)}<ol>${f.items.map(([q]) => `<li>${e(q)}</li>`).join('')}</ol><div class="r">${t('Réponses :', 'Answers:')} ${e(answers)}</div></div></div>
<div class="b"><img src="${logo}"><strong>JG’s Learning English</strong><span>Clear English. For everyone.</span></div></div></body></html>`;
}

// Google Play pictures, from the real screens of the app. Needs Playwright and a preview:
//   npm run web && node scripts/store_pictures.js
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const HERE = path.join(__dirname, '..'), WEB = process.env.WEB || path.join(HERE, 'dist'), OUT = path.join(HERE, 'store', 'play');
const TYPE = { html: 'text/html', js: 'text/javascript', mp3: 'audio/mpeg', ttf: 'font/ttf', png: 'image/png' };
const day = (n) => { const d = new Date(Date.now() - n * 864e5); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const shots = [
  ['today', ['Ton anglais, chaque jour.', 'A little English, every day.'], '/'],
  ['lessons', ['290 leçons, de A1 à C1.', '290 lessons, from A1 to C1.'], '/learn'],
  ['question', ['Réponds et comprends.', 'Answer and understand.'], '/lesson/play?id=a1-004&part=traps', async (p, L) => { await p.getByRole('radio', { name: L.mistakes[0].right, exact: true }).click(); await p.getByRole('button', { name: /Vérifier|Check/ }).click(); }],
  ['dialogue', ['Joue un rôle à voix haute.', 'Play a part out loud.'], '/lesson/play?id=a1-004&part=listen', async (p, L) => { await p.getByRole('button', { name: [...new Set(L.dialogue.lines.map((x) => x.who))][1], exact: true }).click(); await p.getByRole('button', { name: /(Parler|Speak)$/ }).waitFor({ timeout: 20000 }); }],
  ['speak', ['Parle, puis réécoute-toi.', 'Speak, then listen back.'], '/talk/play?topic=daily-routine&level=A1&mode=interview', async (p) => { await p.getByRole('button', { name: /M’aider|Help me/ }).click(); }],
  ['words', ['Tes mots reviennent.', 'Your words come back.'], '/cards', async (p) => { await p.getByRole('button', { name: /Voir la réponse|See the answer/ }).click(); }],
];
const server = http.createServer((q, r) => { let f = WEB + decodeURIComponent(q.url.split('?')[0]); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = WEB + '/index.html'; r.writeHead(200, { 'content-type': TYPE[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(8128);
(async () => {
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const fontFile = path.join(HERE, 'node_modules/@expo-google-fonts/source-serif-4/600SemiBold/SourceSerif4_600SemiBold.ttf');
  const font = `<style>@font-face{font-family:S;src:url(data:font/ttf;base64,${fs.readFileSync(fontFile).toString('base64')})}</style>`;
  await Promise.all(['fr', 'en'].map(async (lang, i) => {
    const L = JSON.parse(fs.readFileSync(path.join(HERE, `src/content/${lang}/lessons/a1-004.json`)));
    const ctx = await browser.newContext({ viewport: { width: 390, height: 760 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, locale: lang === 'fr' ? 'fr-FR' : 'en-GB' });
    const state = { ready: true, lang, level: 'A1', goal: 3, lessons: { 'a1-001': '2027-01-01', 'a1-002': '2027-01-01', 'a1-003': '2027-01-01' }, parts: { 'a1-004': { learn: { ok: 2, n: 2 }, traps: { ok: 5, n: 6 } } }, days: Object.fromEntries([0, 1, 2, 4, 5].map((n) => [day(n), 2])), last: 'a1-004' };
    await ctx.addInitScript((s) => { localStorage['jg-app-v1'] = JSON.stringify(s); }, state);
    fs.mkdirSync(path.join(OUT, lang), { recursive: true });
    const save = async (name, w, h, body) => { const q = await browser.newPage({ viewport: { width: w, height: h } }); await q.setContent(font + body); await q.evaluate(() => document.fonts.ready); await q.screenshot({ path: path.join(OUT, lang, name), type: 'jpeg', quality: 88 }); await q.close(); };
    const p = await ctx.newPage();
    for (const [n, [name, text, url, act]] of shots.entries()) {
      await p.goto('http://localhost:8128' + url); await p.waitForTimeout(900);
      if (act) { await act(p, L); await p.waitForTimeout(600); }
      const img = 'data:image/png;base64,' + (await p.screenshot()).toString('base64');
      await save(`${n + 1}-${name}.jpg`, 1080, 1920, `<body style="margin:0;background:#173A36;height:1920px;overflow:hidden;text-align:center"><div style="font:600 72px/1.15 S;color:#F7F5EF;padding:84px 40px 56px">${text[i]}</div><img src="${img}" style="width:850px;border-radius:48px;box-shadow:0 30px 80px #0008">`);
    }
    const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(HERE, 'store/play-icon-512.png')).toString('base64');
    await save('feature-1024x500.jpg', 1024, 500, `<body style="margin:0;background:#002E30;width:1024px;height:500px;display:flex;align-items:center;justify-content:center;gap:52px"><img src="${logo}" width="330"><div style="font:600 62px/1.15 S;color:#F7F5EF;width:470px">${['L’anglais de A1 à C1', 'English from A1 to C1'][i]}</div>`);
  }));
  await browser.close(); server.close();
})();

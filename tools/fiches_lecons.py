"""One-page summary sheet (PDF) for every lesson, from the written lesson.

Model: the "simple" evening sheet of JG's Learning English validated by JG on 2026-12-29
(fiches-du-soir/outils/fiches.py, anglais()): deep-green page 1080 x 1350, gold accents,
rule, key points, common mistakes, "Your turn" with the answers, logo and invitation to subscribe.
The sheets are in English, like the channel. Text stays text in the PDF (light: a few dozen KB).

Usage:  python3 tools/fiches_lecons.py [a1-001 a1-002 …]   (no id = every lesson)
Writes tools/fiches/lecons/<id>.pdf; then run python3 tools/build.py.
Needs Playwright (node) and the fonts Inter and DejaVu Serif.
"""
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "fiches" / "lecons"
LOGO = ROOT / "brand" / "logo-dark-96.png"
SITE = "johngab7.github.io/JG-s-Learning-English"
e = html.escape

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
@page{size:1080px 1350px;margin:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'DejaVu Sans',sans-serif;-webkit-font-smoothing:antialiased;background:linear-gradient(160deg,#1c4d40 0%,#0d2f27 55%,#0a241e 100%);color:#F6F1E6;padding:56px 64px 0;position:relative}
.z{font-size:31px}
.tag{display:inline-block;background:#C9A24A;color:#0d2f27;font-weight:800;letter-spacing:.12em;font-size:24px;border-radius:40px;padding:12px 28px}
.date{float:right;color:#cfd8cf;font-weight:700;letter-spacing:.1em;font-size:24px;margin-top:12px}
h1{font-family:'DejaVu Serif',serif;font-weight:700;font-size:1.75em;line-height:1.14;margin-top:.9em}
.formule{margin-top:.8em;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-left:8px solid #C9A24A;border-radius:18px;padding:.55em .8em;font-family:'DejaVu Serif',serif;font-size:.95em;line-height:1.45;color:#fff}
h2{font-size:.72em;letter-spacing:.14em;text-transform:uppercase;color:#C9A24A;margin-top:1em;font-weight:800}
.regle{margin-top:.3em;font-size:.92em;line-height:1.42}
.regle li{margin:.28em 0 .28em 1em}
.faux{margin-top:.4em;background:rgba(0,0,0,.18);border-radius:18px;padding:.5em .8em;font-size:.88em;line-height:1.5}
.faux .x{color:#ff8a8d;font-weight:800}.faux .v{color:#8DD3A0;font-weight:800}
.faux .l{margin:.15em 0}
.quiz{margin-top:.8em;border:2px dashed #C9A24A;border-radius:18px;padding:.5em .8em;font-size:.88em;line-height:1.45}
.quiz b{color:#C9A24A}
.quiz ol{margin:.2em 0 0 1.2em}
.rep{margin-top:.35em;font-size:.78em;color:#cfd8cf}
.pied{position:absolute;left:0;right:0;bottom:0;height:140px;background:rgba(0,0,0,.25);display:flex;align-items:center;padding:0 64px;gap:24px;border-top:3px solid #C9A24A}
.pied img{width:96px;height:96px;border-radius:50%}
.pied .cta{font-size:29px;font-weight:800;line-height:1.25}
.pied .cta span{display:block;white-space:nowrap;font-size:19px;font-weight:500;color:#cfd8cf;margin-top:4px}
"""

# Shrinks the text until it sits above the footer (long C1 rules), then marks the page ready.
FIT = """<script>document.fonts.ready.then(()=>{const z=document.querySelector('.z'),p=document.querySelector('.pied');
let s=31;const low=()=>Math.max(...[...z.children].map(c=>c.getBoundingClientRect().bottom));
while(low()>p.getBoundingClientRect().top-18&&s>18){s-=.5;z.style.fontSize=s+'px';}
document.body.dataset.fit=s;document.body.dataset.pret='1';});</script>"""


def blank_items(lesson, n=3):
    """The first items of the first gap-fill exercise: (question, answer)."""
    for ex in lesson.get("exercices", []):
        items = [(q, a) for q, a in ex.get("items", []) if "___" in q and len(q) < 90 and len(a) < 40]
        if len(items) >= 2:
            return ex.get("consigne", ""), items[:n]
    ex = lesson["exercices"][0]
    return ex.get("consigne", ""), [(q, a) for q, a in ex["items"][:2]]


def sheet(lesson):
    k = f'{lesson["niveau"].lower()}-{lesson["n"]:03d}'
    keep = "".join(f"<li>{e(x)}</li>" for x in lesson.get("a_retenir", [])[:4])
    errs = "".join(f'<div class="l"><span class="x">✕</span> {e(bad)} &nbsp;<span class="v">✓</span> <b>{e(good)}</b></div>'
                   for bad, good, *_ in lesson.get("erreurs", [])[:3])
    consigne, items = blank_items(lesson)
    quiz = "".join(f"<li>{e(q)}</li>" for q, _ in items)
    answers = " · ".join(f"{i + 1}. {e(a)}" for i, (_, a) in enumerate(items))
    body = f"""<div class="z"><span class="tag">{lesson["niveau"]} · LESSON {lesson["n"]}</span><span class="date">SUMMARY SHEET</span>
<h1>{e(lesson["titre"])}</h1>
<div class="formule">{e(lesson.get("formule", ""))}</div>
<h2>Key points</h2><ul class="regle">{keep}</ul>
<h2>Don’t say / Say</h2><div class="faux">{errs}</div>
<div class="quiz"><b>Your turn:</b> {e(consigne)}<ol>{quiz}</ol><div class="rep">Answers: {answers}</div></div></div>
<div class="pied"><img src="{LOGO.as_uri()}"><div class="cta">Subscribe for a new English lesson every day<span>Lesson, video, exercises: {SITE}/en/lessons/{k}/</span></div></div>"""
    return k, f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}{FIT}</body></html>'


RENDER = """const { chromium } = require('playwright');
const jobs = require(process.argv[2]);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const j of jobs) {
    await p.goto('file://' + j.html); await p.waitForFunction(() => document.body.dataset.pret === '1');
    const fit = await p.evaluate(() => document.body.dataset.fit);
    await p.pdf({ path: j.pdf, width: '1080px', height: '1350px', printBackground: true, pageRanges: '1' });
    console.log(j.id, fit);
  }
  await b.close();
})();
"""


def main(ids):
    lessons = sorted((ROOT / "data" / "en" / "lessons").glob("*.json"))
    if ids:
        lessons = [p for p in lessons if p.stem in ids]
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        jobs = []
        for p in lessons:
            k, page = sheet(json.loads(p.read_text(encoding="utf-8")))
            h = Path(tmp) / f"{k}.html"
            h.write_text(page, encoding="utf-8")
            jobs.append({"id": k, "html": str(h), "pdf": str(OUT / f"{k}.pdf")})
        (Path(tmp) / "jobs.json").write_text(json.dumps(jobs))
        (Path(tmp) / "render.js").write_text(RENDER)
        out = subprocess.run(["node", str(Path(tmp) / "render.js"), str(Path(tmp) / "jobs.json")], capture_output=True, text=True)
        sys.stdout.write(out.stdout)
        if out.returncode:
            sys.exit(out.stderr)
    small = [l.split() for l in out.stdout.splitlines() if l.split() and float(l.split()[1]) < 22]
    print(f"OK: {len(jobs)} sheet(s) in {OUT}; {len(small)} with small text (< 22 px): {' '.join(x[0] for x in small)}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))

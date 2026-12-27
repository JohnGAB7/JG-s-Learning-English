"""Carrousel « mind marker » JG's Learning English : une page HTML par diapositive, rendue par Chrome.

Usage : python3 build.py <contenu.py> <dossier_sortie>
Le fichier de contenu définit TAG (badge) et S {numéro: (thème "dark"|"light", HTML)}.
"""
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
CONTENU = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
TOTAL = 0
TAG = ""

CSS = f"""
@font-face {{ font-family: Serif; src: url('file://{ICI}/SourceSerifPro-Regular.ttf'); font-weight: 400; }}
@font-face {{ font-family: Serif; src: url('file://{ICI}/SourceSerifPro-Semibold.ttf'); font-weight: 600; }}
:root {{
  --vert: #0E3A32; --vert2: #14473D; --creme: #F6F1E6; --creme2: #EFE7D6;
  --or: #C9A24A; --or-fonce: #8A6A1F; --sauge: #8DB596; --encre: #10241F;
  --gris: #5B6B66; --rouge: #C4493A; --juste: #2C7A55;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1080px; height: 1350px; overflow: hidden; }}
body {{ font-family: Inter, sans-serif; -webkit-font-smoothing: antialiased; }}
.slide {{ position: relative; width: 1080px; height: 1350px; overflow: hidden; }}
main {{ position: absolute; top: 130px; bottom: 120px; left: 96px; right: 96px; display: flex; flex-direction: column; justify-content: center; }}
.dark {{ background: radial-gradient(1200px 900px at 85% 0%, #1B5246 0%, var(--vert) 55%, #0A2E27 100%); color: var(--creme); }}
.light {{ background: linear-gradient(180deg, var(--creme) 0%, var(--creme2) 100%); color: var(--encre); }}
.waves {{ position: absolute; inset: 0; pointer-events: none; }}
.top {{ position: absolute; top: 52px; left: 96px; right: 96px; display: flex; justify-content: space-between; align-items: center; }}
.pill {{ font-weight: 700; font-size: 22px; letter-spacing: .14em; padding: 10px 20px; border-radius: 999px; }}
.dark .pill {{ background: var(--or); color: var(--vert); }}
.light .pill {{ background: var(--vert); color: var(--creme); }}
.count {{ font-weight: 600; font-size: 24px; letter-spacing: .08em; opacity: .7; }}
.foot {{ position: absolute; bottom: 48px; left: 96px; right: 96px; display: flex; justify-content: space-between; align-items: center; font-size: 22px; font-weight: 600; letter-spacing: .04em; }}
.foot .brand {{ display: flex; align-items: center; gap: 12px; opacity: .8; }}
.foot .brand img {{ width: 40px; height: 40px; }}
.foot .swipe {{ color: var(--or); }}
.light .foot .swipe {{ color: var(--or-fonce); }}
h1 {{ font-family: Serif; font-weight: 600; font-size: 104px; line-height: 1.02; letter-spacing: -.01em; }}
h2 {{ font-family: Serif; font-weight: 600; font-size: 74px; line-height: 1.08; letter-spacing: -.005em; }}
.kicker {{ font-weight: 700; font-size: 26px; letter-spacing: .16em; text-transform: uppercase; color: var(--or); margin-bottom: 26px; }}
.light .kicker {{ color: var(--or-fonce); }}
p.lead {{ font-size: 38px; line-height: 1.4; font-weight: 500; }}
.dark p.lead {{ color: #DCE6DF; }}
.light p.lead {{ color: #2A3B36; }}
.wrong, .right {{ display: flex; gap: 22px; align-items: baseline; font-family: Serif; font-size: 50px; line-height: 1.2; }}
.mark {{ flex: none; width: 58px; height: 58px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-family: Inter; font-weight: 800; font-size: 34px; transform: translateY(6px); }}
.wrong .mark {{ background: var(--rouge); color: #fff; }}
.right .mark {{ background: var(--juste); color: #fff; }}
.wrong .t {{ text-decoration: line-through; text-decoration-color: var(--rouge); text-decoration-thickness: 4px; }}
.hl {{ color: var(--or); }}
.light .hl {{ color: var(--or-fonce); }}
.hlbg {{ background: linear-gradient(180deg, transparent 58%, rgba(201,162,74,.45) 58%); padding: 0 4px; }}
.card {{ border-radius: 28px; padding: 40px 44px; }}
.light .card {{ background: #fff; box-shadow: 0 2px 0 rgba(16,36,31,.06), 0 18px 40px -18px rgba(16,36,31,.25); }}
.dark .card {{ background: rgba(255,255,255,.06); border: 1.5px solid rgba(246,241,230,.14); }}
.fr {{ font-size: 30px; color: var(--gris); font-style: italic; margin-bottom: 12px; }}
.dark .fr {{ color: #A9BDB4; }}
.en {{ font-family: Serif; font-size: 50px; line-height: 1.2; }}
.note {{ font-size: 28px; color: var(--gris); margin-top: 12px; line-height: 1.35; }}
.dark .note {{ color: #A9BDB4; }}
b.v {{ color: var(--juste); font-weight: 600; }}
.dark b.v {{ color: #7FD1A3; }}
.formula {{ font-family: Serif; font-weight: 600; font-size: 58px; line-height: 1.2; text-align: center; }}
.chip {{ display: inline-block; padding: 6px 18px; border-radius: 14px; font-family: Inter; font-weight: 700; font-size: 30px; letter-spacing: .02em; }}
"""

WAVES = """<svg class="waves" viewBox="0 0 1080 1350" preserveAspectRatio="none">
<path d="M-50 330 C 300 250, 620 420, 1130 260" stroke="rgba(141,181,150,.13)" stroke-width="2" fill="none"/>
<path d="M-50 380 C 320 300, 640 470, 1130 320" stroke="rgba(141,181,150,.08)" stroke-width="60" fill="none"/>
<path d="M-50 1120 C 340 1040, 700 1200, 1130 1060" stroke="rgba(141,181,150,.10)" stroke-width="2" fill="none"/>
</svg>"""


def page(n, theme, body, swipe=True):
    foot_r = '<span class="swipe">Swipe →</span>' if swipe else '<span class="swipe">Save it ✦</span>'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div class="slide {theme}">{WAVES if theme == 'dark' else ''}
<div class="top"><span class="pill">{TAG}</span><span class="count">{n:02d} / {TOTAL}</span></div>
<main>{body}</main>
<div class="foot"><span class="brand"><img src="file://{ICI}/logo-round.png">JG's Learning English</span>{foot_r}</div>
</div></body></html>"""


def timeline(mode):
    """Frise : « dot » = présent simple (un point sur NOW) ; « bridge » = present perfect (2020 → NOW)."""
    x0, x1, y = 90, 800, 150
    base = f"""<line x1="30" y1="{y}" x2="860" y2="{y}" stroke="currentColor" stroke-opacity=".35" stroke-width="4" stroke-linecap="round"/>
<polygon points="860,{y-12} 886,{y} 860,{y+12}" fill="currentColor" fill-opacity=".35"/>
<text x="{x0}" y="{y+70}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="30" fill="currentColor" fill-opacity=".75">2020</text>
<text x="{x1}" y="{y+70}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#C9A24A">NOW</text>
<line x1="{x1}" y1="{y-40}" x2="{x1}" y2="{y+30}" stroke="#C9A24A" stroke-width="3" stroke-dasharray="6 6"/>"""
    if mode == "dot":
        extra = f"""<circle cx="{x1}" cy="{y}" r="20" fill="#C4493A"/>
<text x="{x1+40}" y="{y-66}" text-anchor="end" font-family="Inter" font-weight="700" font-size="28" fill="#C4493A">present simple: only now</text>
<path d="M{x0+20} {y-14} L{x1-60} {y-14}" stroke="#C4493A" stroke-width="3" stroke-dasharray="4 10" fill="none" opacity=".7"/>
<text x="{x0+40}" y="{y-24}" text-anchor="start" font-family="Inter" font-weight="600" font-size="24" fill="#C4493A" opacity=".85">the years since 2020? lost</text>
<circle cx="{x0}" cy="{y}" r="12" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="4"/>"""
    else:
        extra = f"""<path d="M{x0} {y} Q {(x0+x1)/2} {y-150} {x1} {y}" stroke="#C9A24A" stroke-width="12" fill="none" stroke-linecap="round"/>
<circle cx="{x0}" cy="{y}" r="16" fill="#C9A24A"/><circle cx="{x1}" cy="{y}" r="20" fill="#C9A24A"/>
<text x="{(x0+x1)//2}" y="{y-92}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#C9A24A">present perfect: a bridge to now</text>"""
    return f'<svg viewBox="0 0 900 250" width="888" height="247" style="color:inherit;display:block">{base}{extra}</svg>'


exec(CONTENU.read_text(encoding="utf-8"), globals())
TOTAL = len(S)

for n, (theme, body) in S.items():
    html = OUT / f"{n:02d}.html"
    html.write_text(page(n, theme, body, swipe=n < TOTAL), encoding="utf-8")
    png = OUT / f"{n:02d}.png"
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files", "--force-device-scale-factor=1",
                    f"--window-size=1080,1350", f"--screenshot={png}", f"file://{html}"],
                   check=True, capture_output=True, timeout=60)
    print(png)

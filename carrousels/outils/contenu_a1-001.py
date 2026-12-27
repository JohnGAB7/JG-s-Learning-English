# Contenu du carrousel A1-001 « To be : on n'a pas son âge, on l'est » (exécuté par build.py).
# Notions utilisées : seulement celles d'A1-001 (to be, formes courtes) et d'A1-002 (How old are you?).
TAG = "A1 · THE VERB TO BE"

S = {}

S[1] = ("dark", """
<div class="kicker">The French speaker's classic</div>
<h1>In English, you don't <span class="hl">have</span> your age.</h1>
<div class="card" style="margin-top:70px;padding:44px">
  <div class="wrong" style="font-size:56px"><span class="mark">✕</span><span class="t">I have 25 years.</span></div>
  <div class="right" style="font-size:56px;margin-top:22px"><span class="mark">✓</span><span>I<span class="hl">'m</span> 25.</span></div>
</div>
<p class="lead" style="margin-top:60px;font-size:42px">You <i>are</i> your age. One picture, and you'll never say it wrong again.</p>
""")

S[2] = ("light", """
<div class="kicker">Where the mistake comes from</div>
<h2>French uses <i>avoir</i>. English uses <i>be</i>.</h2>
<div class="card" style="margin-top:64px">
  <div class="fr" style="font-style:normal;font-weight:700;letter-spacing:.1em;font-size:22px">IN FRENCH</div>
  <div class="en">J'<span class="hlbg">ai</span> 25 ans. J'<span class="hlbg">ai</span> faim.</div>
  <div class="note">Literally: “I have 25 years. I have hunger.”</div>
</div>
<div class="card" style="margin-top:34px">
  <div class="fr" style="font-style:normal;font-weight:700;letter-spacing:.1em;font-size:22px">IN ENGLISH</div>
  <div class="en">I<span class="hlbg">'m</span> 25. I<span class="hlbg">'m</span> hungry.</div>
  <div class="note">Literally: “I am 25. I am hungry.”</div>
</div>
<p class="lead" style="margin-top:48px">Translate word for word, and every sentence comes out wrong.</p>
""")

HAND = """<svg viewBox="0 0 200 150" width="200" height="150"><rect x="40" y="18" width="120" height="78" rx="14" fill="none" stroke="#C9A24A" stroke-width="7"/>
<path d="M30 112 Q100 150 170 112" stroke="#F6F1E6" stroke-opacity=".8" stroke-width="9" fill="none" stroke-linecap="round"/>
<path d="M30 112 L18 96 M170 112 L182 96" stroke="#F6F1E6" stroke-opacity=".8" stroke-width="9" stroke-linecap="round"/></svg>"""
PERSON = """<svg viewBox="0 0 200 150" width="200" height="150"><circle cx="100" cy="40" r="26" fill="#C9A24A"/>
<path d="M50 140 Q50 78 100 78 Q150 78 150 140 Z" fill="#C9A24A"/>
<circle cx="100" cy="108" r="14" fill="#0E3A32"/></svg>"""

S[3] = ("dark", f"""
<div class="kicker">The mind picture</div>
<h2><span class="hl">Have</span> is in your hands. <span class="hl">Be</span> is who you are right now.</h2>
<div style="display:flex;gap:30px;margin-top:60px">
  <div class="card" style="flex:1;text-align:center">
    {HAND}
    <div style="font-family:Serif;font-weight:600;font-size:48px;margin-top:14px">HAVE</div>
    <div class="note" style="font-size:30px;line-height:1.5">a phone<br>a sister<br>a car</div>
    <div class="note" style="font-size:24px">things you own</div>
  </div>
  <div class="card" style="flex:1;text-align:center">
    {PERSON}
    <div style="font-family:Serif;font-weight:600;font-size:48px;margin-top:14px;color:#C9A24A">BE</div>
    <div class="note" style="font-size:30px;line-height:1.5;color:#F6F1E6">25<br>hungry<br>cold</div>
    <div class="note" style="font-size:24px">what you are</div>
  </div>
</div>
<p class="lead" style="margin-top:44px">Your age, your hunger, your cold: you don't hold them. You <b style="color:#F6F1E6">are</b> them.</p>
""")

S[4] = ("light", """
<div class="kicker">The rule</div>
<h2>Age, body feelings, right or wrong:</h2>
<div class="card" style="margin-top:56px;text-align:center;padding:52px 30px">
  <div class="formula">subject <span style="color:var(--or-fonce)">+</span> am / is / are <span style="color:var(--or-fonce)">+</span> <span style="white-space:nowrap">age or adjective</span></div>
</div>
<div style="margin-top:56px">
  <div class="right"><span class="mark">✓</span><span>I<b class="v">'m</b> 25. &nbsp;/&nbsp; I<b class="v">'m</b> 25 years old.</span></div>
  <div class="right" style="margin-top:24px"><span class="mark">✓</span><span>She<b class="v">'s</b> hungry.</span></div>
  <div class="right" style="margin-top:24px"><span class="mark">✓</span><span>We<b class="v">'re</b> cold.</span></div>
</div>
""")

PAIRS = [("j'ai faim", "I'm hungry"), ("j'ai soif", "I'm thirsty"), ("j'ai froid", "I'm cold"), ("j'ai chaud", "I'm hot"),
         ("j'ai raison", "I'm right"), ("j'ai tort", "I'm wrong"), ("j'ai peur", "I'm scared"), ("j'ai sommeil", "I'm sleepy")]
GRID = "".join(f"""<div class="card" style="padding:22px 28px"><div class="fr" style="font-size:26px;margin-bottom:6px">{fr}</div>
<div class="en" style="font-size:42px">I<b class="v">'m</b> {en[4:]}</div></div>""" for fr, en in PAIRS)

S[5] = ("light", f"""
<div class="kicker">The 8 to know by heart</div>
<h2>Every “j'ai…” here becomes “I'm…”</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:50px">{GRID}</div>
""")

S[6] = ("dark", """
<div class="kicker">The weather twin</div>
<h2>French says <i>il fait</i>. English says <span class="hl">it is</span>.</h2>
<div style="margin-top:56px;display:flex;flex-direction:column;gap:24px">
  <div class="card" style="padding:28px 40px"><div class="fr">Il fait froid.</div><div class="en">It<span class="hl">'s</span> cold.</div></div>
  <div class="card" style="padding:28px 40px"><div class="fr">Il fait chaud.</div><div class="en">It<span class="hl">'s</span> hot.</div></div>
  <div class="card" style="padding:28px 40px"><div class="fr">Il fait beau.</div><div class="en">It<span class="hl">'s</span> sunny. / It<span class="hl">'s</span> a nice day.</div></div>
</div>
<p class="lead" style="margin-top:44px">Never “it makes cold”. The weather <b style="color:#F6F1E6">is</b>, it doesn't “make”.</p>
""")

S[7] = ("light", """
<div class="kicker">Worked examples</div>
<h2 style="font-size:66px">Three sentences, decoded.</h2>
<div class="card" style="margin-top:36px;padding:28px 38px">
  <div class="fr">Mon frère a 30 ans.</div>
  <div class="en">My brother <b class="v">is</b> 30.</div>
  <div class="note">“My brother” = he → <b>is</b>. Add “years old” or nothing, never “years” alone.</div>
</div>
<div class="card" style="margin-top:20px;padding:28px 38px">
  <div class="fr">Quel âge as-tu ?</div>
  <div class="en">How old <b class="v">are</b> you?</div>
  <div class="note">Word for word: “how old are you”. The question also uses <b>be</b>.</div>
</div>
<div class="card" style="margin-top:20px;padding:28px 38px">
  <div class="fr">Nous avons froid et faim.</div>
  <div class="en">We<b class="v">'re</b> cold and hungry.</div>
  <div class="note">One verb for both: we + <b>are</b> + cold and hungry.</div>
</div>
""")

S[8] = ("dark", """
<div class="kicker">The 3 traps</div>
<h2>Spot them before they spot you.</h2>
<div style="margin-top:56px;display:flex;flex-direction:column;gap:30px">
  <div class="card" style="padding:30px 40px">
    <div class="wrong" style="font-size:42px"><span class="mark">✕</span><span class="t">I'm 25 years.</span></div>
    <div class="right" style="font-size:42px;margin-top:14px"><span class="mark">✓</span><span>I'm 25. / I'm 25 <span class="hl">years old</span>.</span></div>
  </div>
  <div class="card" style="padding:30px 40px">
    <div class="wrong" style="font-size:42px"><span class="mark">✕</span><span class="t">I have hungry.</span></div>
    <div class="right" style="font-size:42px;margin-top:14px"><span class="mark">✓</span><span>I<span class="hl">'m</span> hungry.</span></div>
  </div>
  <div class="card" style="padding:30px 40px">
    <div class="wrong" style="font-size:42px"><span class="mark">✕</span><span class="t">It makes cold today.</span></div>
    <div class="right" style="font-size:42px;margin-top:14px"><span class="mark">✓</span><span>It<span class="hl">'s</span> cold today.</span></div>
  </div>
</div>
""")

S[9] = ("dark", """
<div class="kicker">Your turn</div>
<h2 style="font-size:66px">Complete in English.</h2>
<div style="margin-top:40px;display:flex;flex-direction:column;gap:18px">
  <div class="card" style="padding:22px 38px"><div class="fr">Ma sœur a 12 ans.</div><div class="en" style="font-size:42px">1. My sister ______ 12.</div></div>
  <div class="card" style="padding:22px 38px"><div class="fr">J'ai soif.</div><div class="en" style="font-size:42px">2. I ______ ______.</div></div>
  <div class="card" style="padding:22px 38px"><div class="fr">Il fait chaud aujourd'hui.</div><div class="en" style="font-size:42px">3. ______ hot today.</div></div>
  <div class="card" style="padding:22px 38px"><div class="fr">Tu as raison !</div><div class="en" style="font-size:42px">4. You ______ ______!</div></div>
</div>
<p class="lead" style="margin-top:32px">Answers on the next slide. Comment yours first!</p>
""")

S[10] = ("light", f"""
<div class="kicker">Answers</div>
<div style="display:flex;flex-direction:column;gap:12px;font-family:Serif;font-size:42px;line-height:1.3">
  <div>1. My sister <b class="v">is</b> 12.</div>
  <div>2. I<b class="v">'m thirsty</b>.</div>
  <div>3. <b class="v">It's</b> hot today.</div>
  <div>4. You<b class="v">'re right</b>!</div>
</div>
<div class="card" style="margin-top:44px;background:var(--vert)!important;color:var(--creme);text-align:center;padding:42px 36px">
  <div style="font-weight:700;letter-spacing:.16em;font-size:22px;color:var(--or)">REMEMBER THIS</div>
  <div style="font-family:Serif;font-size:46px;line-height:1.3;margin-top:16px">j'ai 25 ans · faim · froid<br><span style="color:var(--or)">↓</span><br>I'm 25 · hungry · cold</div>
  <div style="font-family:Serif;font-size:36px;line-height:1.3;margin-top:14px;color:#A9BDB4">il fait froid → it's cold</div>
</div>
<div style="display:flex;align-items:center;gap:30px;margin-top:40px">
  <img src="file://{ICI}/logo-round.png" style="width:140px;height:140px">
  <div style="font-size:28px;line-height:1.45;color:#2A3B36"><b>Full lesson A1-001 + exercises, free:</b><br>link in bio · JG's Learning English<br><span style="color:var(--gris)">Save this card and say your age right.</span></div>
</div>
""")

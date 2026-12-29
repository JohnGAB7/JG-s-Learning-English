# Contenu du carrousel A1-011 « I am teacher » (articles a / an / zéro article), exécuté par build.py.
# Notions utilisées : A1-011 (a, an, the, pas d'article), A1-001 (to be), A1-004 (négation), A1-006 (présent simple).
TAG = "A1 · A, AN, THE"

S = {}

S[1] = ("dark", """
<div class="kicker">5-second challenge</div>
<h1>Can you spot the mistake?</h1>
<div class="card" style="margin-top:70px;padding:50px 44px;text-align:center">
  <div style="font-family:Serif;font-size:76px;line-height:1.1">“I am teacher.”</div>
  <div style="margin-top:26px;font-weight:700;font-size:26px;letter-spacing:.14em;color:#C9A24A">ONE WORD IS MISSING</div>
</div>
<p class="lead" style="margin-top:60px;font-size:42px">Most French speakers miss it. Find it, then swipe for the answer and the picture that fixes it.</p>
""")

S[2] = ("light", """
<div class="kicker">The answer: I'm <u>a</u> teacher</div>
<h2>French and English put articles in opposite places.</h2>
<div class="card" style="margin-top:60px">
  <div class="fr" style="font-style:normal;font-weight:700;letter-spacing:.1em;font-size:22px">IN FRENCH</div>
  <div class="en">Je suis <span class="hlbg">&nbsp;∅&nbsp;</span> ingénieur. <span class="hlbg">La</span> vie est belle.</div>
  <div class="note">No article for a job, an article for a general idea.</div>
</div>
<div class="card" style="margin-top:34px">
  <div class="fr" style="font-style:normal;font-weight:700;letter-spacing:.1em;font-size:22px">IN ENGLISH</div>
  <div class="en">I'm <span class="hlbg">an</span> engineer. <span class="hlbg">&nbsp;∅&nbsp;</span> Life is beautiful.</div>
  <div class="note">An article for a job, no article for a general idea.</div>
</div>
<p class="lead" style="margin-top:44px">Copy the French, and you get both wrong.</p>
""")

CELL = "border-radius:22px;padding:30px 26px;text-align:center;font-family:Serif;font-size:46px;line-height:1.2"
S[3] = ("dark", f"""
<div class="kicker">The mind picture</div>
<h2>The articles <span class="hl">swap places.</span></h2>
<div style="position:relative;margin-top:56px">
  <div style="display:grid;grid-template-columns:200px 1fr 1fr;gap:18px;align-items:center">
    <div></div>
    <div style="text-align:center;font-weight:700;letter-spacing:.14em;font-size:24px;color:#A9BDB4">FRENCH</div>
    <div style="text-align:center;font-weight:700;letter-spacing:.14em;font-size:24px;color:#C9A24A">ENGLISH</div>
    <div style="font-weight:700;font-size:28px;color:#DCE6DF">A job</div>
    <div style="{CELL};background:rgba(255,255,255,.06);border:1.5px solid rgba(246,241,230,.14)"><span style="color:#C4493A">∅</span> professeur</div>
    <div style="{CELL};background:rgba(201,162,74,.14);border:1.5px solid rgba(201,162,74,.5)"><span style="color:#C9A24A;font-weight:600">a</span> teacher</div>
    <div style="font-weight:700;font-size:28px;color:#DCE6DF">A general idea</div>
    <div style="{CELL};background:rgba(255,255,255,.06);border:1.5px solid rgba(246,241,230,.14)"><span style="color:#C9A24A;font-weight:600">la</span> vie</div>
    <div style="{CELL};background:rgba(201,162,74,.14);border:1.5px solid rgba(201,162,74,.5)"><span style="color:#C4493A">∅</span> life</div>
  </div>
</div>
<p class="lead" style="margin-top:56px">Where French has an article, English has none. Where French has none, English needs one.</p>
""")

S[4] = ("light", """
<div class="kicker">The rule</div>
<h2>Two rules, one for each side.</h2>
<div class="card" style="margin-top:50px;padding:36px 40px">
  <div class="fr" style="font-style:normal;font-weight:700;letter-spacing:.1em;font-size:22px">A JOB (ONE PERSON)</div>
  <div class="formula" style="font-size:50px;text-align:left">subject + be + <span style="color:var(--or-fonce)">a / an</span> + job</div>
  <div class="right" style="font-size:42px;margin-top:16px"><span class="mark">✓</span><span>She<b class="v">'s a</b> nurse.</span></div>
</div>
<div class="card" style="margin-top:28px;padding:36px 40px">
  <div class="fr" style="font-style:normal;font-weight:700;letter-spacing:.1em;font-size:22px">A GENERAL IDEA</div>
  <div class="formula" style="font-size:50px;text-align:left"><span style="color:var(--or-fonce)">no article</span> + noun</div>
  <div class="right" style="font-size:42px;margin-top:16px"><span class="mark">✓</span><span><b class="v">Life</b> is short. I love <b class="v">music</b>.</span></div>
</div>
<p class="lead" style="margin-top:36px">Several people? No “a”: <b>They're teachers.</b></p>
""")

JOBS = [("a", "teacher", "/t/"), ("a", "nurse", "/n/"), ("an", "engineer", "/e/"), ("an", "artist", "/ɑː/"), ("a", "doctor", "/d/"), ("an", "architect", "/ɑː/")]
JOBROWS = "".join(f"""<div style="display:flex;align-items:baseline;gap:14px;padding:14px 0;border-top:1.5px solid rgba(16,36,31,.08)">
<span style="font-family:Serif;font-size:44px;color:#5B6B66">I'm</span><b style="font-family:Serif;font-size:44px;color:var(--juste);min-width:66px">{a}</b>
<span style="font-family:Serif;font-size:44px">{w}.</span><span class="note" style="margin:0 0 0 auto;font-size:24px">{snd} → {'vowel' if a == 'an' else 'consonant'} sound</span></div>""" for a, w, snd in JOBS)

S[5] = ("light", f"""
<div class="kicker">One sentence, one word to change</div>
<h2>Swap the job. Let the sound choose <i>a</i> or <i>an</i>.</h2>
<div class="card" style="margin-top:44px;padding:20px 40px 26px">{JOBROWS}</div>
<p class="lead" style="margin-top:36px">Say each one out loud: <b>an</b> before a vowel <i>sound</i>, <b>a</b> before a consonant <i>sound</i>.</p>
""")

S[6] = ("dark", """
<div class="kicker">The other side of the swap</div>
<h2>Talking in general? <span class="hl">Drop the article.</span></h2>
<div style="margin-top:50px;display:flex;flex-direction:column;gap:22px">
  <div class="card" style="padding:26px 40px"><div class="fr">La vie est belle.</div><div class="en"><span class="hl">Life</span> is beautiful.</div></div>
  <div class="card" style="padding:26px 40px"><div class="fr">J'adore la musique.</div><div class="en">I love <span class="hl">music</span>.</div></div>
  <div class="card" style="padding:26px 40px"><div class="fr">Les chiens sont fidèles.</div><div class="en"><span class="hl">Dogs</span> are loyal.</div></div>
</div>
<p class="lead" style="margin-top:40px">“The” is for one specific thing: <b style="color:#F6F1E6">the music in this café.</b></p>
""")

S[7] = ("light", """
<div class="kicker">Worked examples</div>
<h2 style="font-size:66px">Three sentences, decoded.</h2>
<div class="card" style="margin-top:36px;padding:28px 38px">
  <div class="fr">Ma mère est infirmière.</div>
  <div class="en">My mother <b class="v">is a</b> nurse.</div>
  <div class="note">A job, one person → <b>a</b>. “nurse” starts with the consonant sound /n/.</div>
</div>
<div class="card" style="margin-top:20px;padding:28px 38px">
  <div class="fr">Il est architecte.</div>
  <div class="en">He<b class="v">'s an</b> architect.</div>
  <div class="note">A job → article. “architect” starts with a vowel sound → <b>an</b>.</div>
</div>
<div class="card" style="margin-top:20px;padding:28px 38px">
  <div class="fr">J'aime le café.</div>
  <div class="en">I like <b class="v">coffee</b>.</div>
  <div class="note">Coffee in general, not one cup → no article.</div>
</div>
""")

S[8] = ("dark", """
<div class="kicker">The 3 traps</div>
<h2>Spot them before they spot you.</h2>
<div style="margin-top:56px;display:flex;flex-direction:column;gap:30px">
  <div class="card" style="padding:30px 40px">
    <div class="wrong" style="font-size:42px"><span class="mark">✕</span><span class="t">She is doctor.</span></div>
    <div class="right" style="font-size:42px;margin-top:14px"><span class="mark">✓</span><span>She's <span class="hl">a</span> doctor.</span></div>
  </div>
  <div class="card" style="padding:30px 40px">
    <div class="wrong" style="font-size:42px"><span class="mark">✕</span><span class="t">The life is short.</span></div>
    <div class="right" style="font-size:42px;margin-top:14px"><span class="mark">✓</span><span><span class="hl">Life</span> is short.</span></div>
  </div>
  <div class="card" style="padding:30px 40px">
    <div class="wrong" style="font-size:42px"><span class="mark">✕</span><span class="t">I study for a hour every day.</span></div>
    <div class="right" style="font-size:42px;margin-top:14px"><span class="mark">✓</span><span>I study for <span class="hl">an</span> hour every day.</span></div>
  </div>
</div>
""")

S[9] = ("dark", """
<div class="kicker">Your turn</div>
<h2 style="font-size:66px">Complete in English.</h2>
<div style="margin-top:40px;display:flex;flex-direction:column;gap:18px">
  <div class="card" style="padding:22px 38px"><div class="fr">Mon père est policier.</div><div class="en" style="font-size:42px">1. My father is ______ police officer.</div></div>
  <div class="card" style="padding:22px 38px"><div class="fr">Elle est artiste.</div><div class="en" style="font-size:42px">2. She's ______ artist.</div></div>
  <div class="card" style="padding:22px 38px"><div class="fr">J'adore le sport.</div><div class="en" style="font-size:42px">3. I love ______ sport.</div></div>
  <div class="card" style="padding:22px 38px"><div class="fr">Nous sommes étudiants.</div><div class="en" style="font-size:42px">4. We're ______ students.</div></div>
</div>
<p class="lead" style="margin-top:32px">Careful: sometimes the answer is <b style="color:#F6F1E6">nothing</b>. Comment yours first!</p>
""")

S[10] = ("light", f"""
<div class="kicker">Answers</div>
<div style="display:flex;flex-direction:column;gap:12px;font-family:Serif;font-size:42px;line-height:1.3">
  <div>1. My father is <b class="v">a</b> police officer.</div>
  <div>2. She's <b class="v">an</b> artist.</div>
  <div>3. I love <b class="v">∅</b> sport. <span style="font-family:Inter;font-size:26px;color:var(--gris)">(general idea)</span></div>
  <div>4. We're <b class="v">∅</b> students. <span style="font-family:Inter;font-size:26px;color:var(--gris)">(plural: no “a”)</span></div>
</div>
<div class="card" style="margin-top:40px;background:var(--vert)!important;color:var(--creme);text-align:center;padding:40px 36px">
  <div style="font-weight:700;letter-spacing:.16em;font-size:22px;color:var(--or)">REMEMBER THIS</div>
  <div style="font-family:Serif;font-size:44px;line-height:1.3;margin-top:16px">je suis ∅ prof · j'aime la musique<br><span style="color:var(--or)">↓ the articles swap ↓</span><br>I'm a teacher · I love ∅ music</div>
</div>
<div class="card" style="margin-top:30px;padding:26px 36px;border:2px dashed var(--or-fonce);background:transparent!important;box-shadow:none!important">
  <div style="font-weight:700;letter-spacing:.14em;font-size:22px;color:var(--or-fonce)">YOUR SENTENCE 👇</div>
  <div style="font-family:Serif;font-size:42px;margin-top:8px">Write “I'm a / an + your job” in the comments.</div>
</div>
<div style="display:flex;align-items:center;gap:30px;margin-top:26px">
  <img src="file://{ICI}/logo-round.png" style="width:140px;height:140px">
  <div style="font-size:28px;line-height:1.45;color:#2A3B36"><b>Full lesson A1-011 + exercises, free:</b><br>link in bio · JG's Learning English</div>
</div>
""")

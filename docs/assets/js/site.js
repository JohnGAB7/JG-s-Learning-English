document.addEventListener("DOMContentLoaded",()=>{
  const toggle=document.querySelector(".menu-toggle");
  const nav=document.querySelector(".nav-links");
  if(toggle&&nav){
    const isFrench=document.documentElement.lang.toLowerCase().startsWith("fr");
    const openLabel=isFrench?"Ouvrir le menu":"Open menu";
    const closeLabel=isFrench?"Fermer le menu":"Close menu";
    const setOpen=(open,returnFocus=false)=>{
      nav.classList.toggle("is-open",open);
      toggle.setAttribute("aria-expanded",String(open));
      toggle.setAttribute("aria-label",open?closeLabel:openLabel);
      if(!open&&returnFocus)toggle.focus();
    };
    toggle.addEventListener("click",()=>setOpen(!nav.classList.contains("is-open")));
    document.addEventListener("keydown",event=>{
      if(event.key==="Escape"&&nav.classList.contains("is-open"))setOpen(false,true);
    });
    document.addEventListener("click",event=>{
      if(nav.classList.contains("is-open")&&!nav.contains(event.target)&&!toggle.contains(event.target))setOpen(false);
    });
    nav.addEventListener("click",event=>{
      if(event.target.closest("a"))setOpen(false);
    });
    window.addEventListener("resize",()=>{
      if(window.matchMedia("(min-width: 851px)").matches)setOpen(false);
    });
  }
  const search=document.querySelector("[data-search]");
  const filter=document.querySelector("[data-filter]");
  const cards=[...document.querySelectorAll("[data-lesson]")];
  const empty=document.querySelector("[data-empty]");
  const sections=[...document.querySelectorAll("[data-module-section]")];
  const isFrenchLib=document.documentElement.lang.toLowerCase().startsWith("fr");
  const lessonWord=isFrenchLib?"leçon":"lesson";
  const lessonsWord=isFrenchLib?"leçons":"lessons";
  const apply=()=>{
    const q=(search?.value||"").trim().toLocaleLowerCase();
    const f=filter?.value||"all";
    let visible=0;
    cards.forEach(card=>{
      const text=(card.textContent+" "+(card.dataset.keywords||"")).toLocaleLowerCase();
      const category=card.dataset.category||"all";
      card.hidden=!(text.includes(q)&&(f==="all"||f===category||(f==="video"&&!!card.querySelector(".lesson-video"))));
      if(!card.hidden)visible++;
    });
    sections.forEach(sec=>{
      const kept=[...sec.querySelectorAll("[data-lesson]")].filter(c=>!c.hidden).length;
      sec.hidden=kept===0;
      const counter=sec.querySelector("[data-visible-count]");
      if(counter)counter.textContent=kept+" "+(kept===1?lessonWord:lessonsWord);
    });
    if(empty)empty.hidden=visible!==0;
  };
  search?.addEventListener("input",apply);
  filter?.addEventListener("change",apply);
  apply();
});

/* ---- JG’s Learning English: light/dark theme ------------------------------
 * Le thème initial est posé AVANT la première peinture par un script inline
 * du <head> qui lit `localStorage.getItem("jg-learning-theme")||localStorage.getItem("ab-theme")`. Ici on se contente
 * de câbler la bascule : clic ↔ data-theme ↔ localStorage.
 */
document.addEventListener("DOMContentLoaded",()=>{
  const btns=document.querySelectorAll("[data-theme-toggle]");
  if(!btns.length)return;
  const html=document.documentElement;
  const getCurrent=()=>{
    const explicit=html.getAttribute("data-theme");
    if(explicit==="dark"||explicit==="light")return explicit;
    return matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";
  };
  const apply=(t)=>{
    html.setAttribute("data-theme",t);
    try{localStorage.setItem("jg-learning-theme",t);}catch(e){}
    const metaTheme=document.querySelector('meta[name="theme-color"]');
    if(metaTheme)metaTheme.setAttribute("content",t==="dark"?"#0D1C1A":"#F7F5EF");
  };
  btns.forEach(b=>{
    b.addEventListener("click",()=>apply(getCurrent()==="dark"?"light":"dark"));
  });
});

/* ---- Table des matières sticky sur les pages leçons ---------------------
 * Alimentée par les <h2> de .lesson-content. Indique la section active
 * pendant le défilement. Pas de polyfill : IntersectionObserver suffit.
 */
document.addEventListener("DOMContentLoaded",()=>{
  const nav=document.querySelector("[data-lesson-toc]");
  const content=document.querySelector(".lesson-content");
  if(!nav||!content)return;
  const headings=content.querySelectorAll("h2");
  if(!headings.length){nav.remove();return;}
  const list=document.createElement("ol");
  list.className="lesson-toc-list";
  const links=new Map();
  headings.forEach((h,i)=>{
    if(!h.id)h.id="s-"+(i+1)+"-"+(h.textContent||"").toLowerCase().replace(/[^\w]+/g,"-").slice(0,40);
    const li=document.createElement("li");
    const a=document.createElement("a");
    a.href="#"+h.id;
    a.textContent=h.textContent;
    li.appendChild(a);
    list.appendChild(li);
    links.set(h.id,a);
  });
  nav.appendChild(list);
  const io=new IntersectionObserver((entries)=>{
    entries.forEach(e=>{
      const a=links.get(e.target.id);
      if(!a)return;
      if(e.isIntersecting)a.classList.add("is-active");
      else a.classList.remove("is-active");
    });
  },{rootMargin:"-30% 0px -60% 0px",threshold:0});
  headings.forEach(h=>io.observe(h));
});


/* ---- Interactive exercises -------------------------------------------------
   Built in the browser from the exercise list and its answer key (<details class="answer">), so the
   lesson files keep their format and the page still works, and prints, without JavaScript.
   An automatic check can never know every correct translation: when an answer differs from the key,
   the learner sees the key and decides. Best scores stay in this browser (jg-exercises-v1). */
const JGGrade=(function(){
  const plain=s=>s.normalize("NFKC").replace(/[’‘`]/g,"'").replace(/[“”«»"]/g," ").replace(/\s+/g," ").trim();
  const strict=s=>plain(s).replace(/\s+([.,;:!?])/g,"$1").replace(/[.]$/,"");
  const squash=s=>plain(s).toLowerCase().replace(/[–—‐‑-]/g," ").replace(/…|\.\.\./g," ").replace(/[.,;:!?/✓]/g," ").replace(/\s+/g," ").trim();
  /* Every reading of the short forms: "she's" is "she is" or "she has". */
  const forms=s=>{
    const b=squash(s).replace(/\bcan't\b|\bcannot\b/g,"can not").replace(/\bwon't\b/g,"will not").replace(/\bshan't\b/g,"shall not").replace(/n't\b/g," not")
      .replace(/'m\b/g," am").replace(/'re\b/g," are").replace(/'ve\b/g," have").replace(/'ll\b/g," will").replace(/\blet's\b/g,"let us");
    const out=new Set();
    ["'s"," is"," has"].forEach(x=>["'d"," would"," had"].forEach(y=>out.add(b.replace(/'s\b/g,x).replace(/'d\b/g,y).replace(/\s+/g," ").trim())));
    return out;
  };
  const meets=(a,b)=>{for(const x of a)if(x&&b.has(x))return true;return false;};
  const words=s=>s.trim().split(/\s+/);
  /* "Having arrived / When she arrived at the hotel, she took a shower." gives two full sentences. */
  const slashed=s=>{
    const p=s.split(/\s+\/\s+/);if(p.length<2)return [s];
    const out=[...p];
    for(let i=0;i+1<p.length;i++){const a=words(p[i]),b=words(p[i+1]);
      for(let k=1;k<=4;k++){
        if(b.length>k&&Math.abs(k-a.length)<=1)out.push(a.concat(b.slice(k)).join(" "));
        if(a.length>k&&Math.abs(k-b.length)<=1)out.push(a.slice(0,-k).concat(b).join(" "));
      }}
    return out;
  };
  /* "Frankly (Honestly), …", "(that)", "(ou : Really?)", "(US: a ride)". */
  const bracketed=s=>{
    const m=/\s*\(([^()]*)\)/.exec(s);if(!m)return [s];
    const before=s.slice(0,m.index),after=s.slice(m.index+m[0].length),glue=/^[A-Za-z]/.test(after)?" ":"";
    const or=/^(?:ou|or|also|aussi)\b\s*:?\s*(.+)$/i.exec(m[1]),inner=(or?or[1]:m[1].replace(/^[A-Za-zÀ-ÿ. ]{2,12}\s?:\s*/,"")).trim();
    const out=[before+glue+after,before+" "+inner+" "+after];
    if(or||/\w\s*:/.test(m[1]))out.push(inner);
    const b=words(before),n=words(inner).length;
    for(let k=1;k<=Math.min(4,b.length);k++)if(Math.abs(k-n)<=1)out.push(b.slice(0,-k).concat([inner]).join(" ")+" "+after);
    return out.flatMap(bracketed);
  };
  const STRICT=/contract|court|short|majuscule|capital|ponctu|punctu|virgule|comma|apostrophe|trait d.union|hyphen|orthograph|spelling/i;
  const make=(q,a,brief)=>{
    const blanks=(q.match(/_{2,}/g)||[]).length;
    const accepted=[...new Set((blanks>1?[a]:slashed(a)).flatMap(bracketed).concat(a).map(x=>x.trim()).filter(Boolean))];
    if(blanks){
      const hintless=q.replace(/\s*\([^)]*\)/g,"");
      accepted.slice().forEach(x=>{const parts=blanks>1?x.split(/\s*(?:…|\.\.\.|[/;,])\s*/).filter(Boolean):[x];
        if(parts.length===blanks){let i=0;accepted.push(hintless.replace(/\s*_{2,}/g,()=>{const w=parts[i++];return (/^'/.test(w)?"":" ")+w;}).trim());}});
    }
    const key=accepted.map(forms),sharp=new Set(accepted.map(strict)),qf=forms(q);
    /* When the question itself would pass the tolerant check, the point is the form: compare exactly. */
    const exact=STRICT.test(brief)||key.some(k=>meets(qf,k));
    /* "—" in the key means "no article": "-", "0" and "ø" are accepted for it. */
    const zero=s=>squash(s.replace(/(^|[\s…,;/])[—–\-0øØ](?=$|[\s…,;/])/g,"$1 ø "));
    if(blanks&&/(^|[\s…])[—–](?=$|[\s…])/.test(a))return value=>zero(value)===zero(a);
    return value=>exact?sharp.has(strict(value))||(!meets(qf,forms(value))&&!STRICT.test(brief)&&key.some(k=>meets(forms(value),k))):key.some(k=>meets(forms(value),k));
  };
  const options=(q,answers,brief)=>{
    const own=/\(([^()]*\s\/\s[^()]*)\)/.exec(q);
    return own?own[1].split(/\s+\/\s+/).map(s=>s.trim()):null;
  };
  /* "Complete with who or which": the same few answers, all named in the instructions, become buttons. */
  const shared=(answers,brief)=>{
    const set=[...new Map(answers.map(a=>[a.trim().toLowerCase(),/^[A-Z][a-z]/.test(a.trim())?a.trim()[0].toLowerCase()+a.trim().slice(1):a.trim()])).values()],low=" "+squash(brief.replace(/[—–]/g," ø "))+" ",as=x=>/^[—–]$/.test(x)?"ø":squash(x);
    return answers.length>=4&&set.length>=2&&set.length<=5&&set.every(x=>low.includes(" "+as(x)+" "))?set:null;
  };
  return {make,options,shared,squash};
})();
if(typeof module!=="undefined")module.exports=JGGrade;

if(typeof document!=="undefined")document.addEventListener("DOMContentLoaded",()=>{
  const FR=document.documentElement.lang==="fr",T=(en,fr)=>FR?fr:en;
  const holder=document.querySelector("[data-lesson-done]");
  const boxes=[...document.querySelectorAll(".exercise")];
  if(!holder||!boxes.length)return;
  const id=holder.dataset.lessonDone,KEY="jg-exercises-v1";
  const el=(tag,cls,text)=>{const x=document.createElement(tag);if(cls)x.className=cls;if(text)x.textContent=text;return x;};
  const read=()=>{try{const v=JSON.parse(localStorage.getItem(KEY)||"{}");return v&&typeof v==="object"&&!Array.isArray(v)?v:{};}catch(e){return {};}};
  const scores=boxes.map(()=>null);
  const total=el("p","ex-total ex-ui");total.setAttribute("role","status");
  const showTotal=()=>{
    const done=scores.filter(Boolean),ok=done.reduce((n,s)=>n+s.ok,0),all=done.reduce((n,s)=>n+s.n,0),best=read()[id];
    total.textContent=all?T(`Your score in this lesson: ${ok} out of ${all}.`,`Ton score dans cette leçon : ${ok} sur ${all}.`)
      :best?T(`Your best score in this lesson: ${best.ok} out of ${best.n}.`,`Ton meilleur score dans cette leçon : ${best.ok} sur ${best.n}.`):"";
    total.hidden=!total.textContent;
    const full=scores.filter(s=>s!==undefined);
    if(all&&full.every(Boolean)){const d=read();if(!d[id]||ok/all>=d[id].ok/d[id].n){d[id]={ok,n:all,at:new Date().toISOString()};try{localStorage.setItem(KEY,JSON.stringify(d));}catch(e){}}}
  };
  boxes.forEach((box,bi)=>{
    const qs=[...box.querySelectorAll(":scope > ol > li")],key=box.querySelector("details.answer"),as=[...key.querySelectorAll("li")].map(x=>x.textContent);
    if(!qs.length||qs.length!==as.length){scores[bi]=undefined;return;}
    const brief=box.querySelector("h3").textContent+" "+(box.querySelector("p")?.textContent||"");
    const free=qs.length===1&&/^(exemple|example|sample|model)/i.test(qs[0].textContent.trim());
    const status=el("p","ex-status ex-ui");status.setAttribute("role","status");
    const row=el("div","ex-actions ex-ui");
    const btn=(label,cls)=>{const b=el("button","button "+cls,label);b.type="button";row.append(b);return b;};
    if(free){
      scores[bi]=undefined;
      qs[0].parentElement.classList.add("ex-hidden");
      const area=el("textarea","activity-response ex-ui");area.rows=5;area.setAttribute("aria-label",T("Your answer","Ta réponse"));area.lang="en";area.spellcheck=false;
      area.placeholder=T("Write your answer here, in English.","Écris ta réponse ici, en anglais.");
      const see=btn(T("Compare with a model answer","Comparer avec un exemple"),"button-outline");
      see.addEventListener("click",()=>{key.open=true;key.scrollIntoView({block:"nearest",behavior:"smooth"});});
      key.before(area,row);return;
    }
    const set=JGGrade.shared(as,brief);
    const items=qs.map((li,i)=>{
      const text=li.textContent,test=JGGrade.make(text,as[i],brief),opts=set||JGGrade.options(text,as,brief);
      const it={ok:false,shown:false,value:"",focus:null,test};
      const wrap=el("div","ex-field ex-ui"),mark=el("span","ex-mark");mark.setAttribute("aria-hidden","true");
      const name=T("Answer ","Réponse ")+(i+1);
      if(opts&&(set||opts.some(o=>it.test(o)))){
        const g=el("div","ex-choices");g.setAttribute("role","group");g.setAttribute("aria-label",name);
        it.controls=opts.map(o=>{const b=el("button","ex-choice",o);b.type="button";b.setAttribute("aria-pressed","false");
          b.addEventListener("click",()=>{it.value=o;it.controls.forEach(c=>c.setAttribute("aria-pressed",String(c===b)));clear();});g.append(b);return b;});
        wrap.append(g);it.reset=()=>it.controls.forEach(c=>c.setAttribute("aria-pressed","false"));
      }else{
        const inp=el(as[i].length>45?"textarea":"input","ex-input");if(inp.tagName==="TEXTAREA")inp.rows=2;else inp.type="text";
        inp.setAttribute("aria-label",name);inp.autocomplete="off";inp.setAttribute("autocapitalize","off");inp.spellcheck=false;
        inp.addEventListener("input",()=>{it.value=inp.value;clear();});
        inp.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();const next=items[i+1]?.controls?.[0];if(next&&!next.disabled)next.focus();else check.click();}});
        it.controls=[inp];it.reset=()=>{inp.value="";};wrap.append(inp);
      }
      const clear=()=>{li.classList.remove("is-ok","is-ko");mark.textContent="";};
      const fb=el("div","ex-feedback ex-ui");fb.hidden=true;
      it.paint=()=>{li.classList.toggle("is-ok",it.ok);li.classList.toggle("is-ko",!it.ok);mark.textContent=it.ok?"✓":"✗";};
      it.reveal=()=>{
        it.controls.forEach(c=>{c.disabled=true;});if(it.ok)return;
        fb.hidden=false;fb.textContent="";fb.append(el("span","",T("Answer: ","Réponse : ")),el("strong","",as[i]));
        if(it.value.trim()&&!opts){const mine=el("button","ex-mine",T("Mine is right too","La mienne est juste aussi"));mine.type="button";
          mine.addEventListener("click",()=>{it.ok=true;it.paint();mine.remove();report();});fb.append(mine);}
      };
      it.clear=()=>{it.ok=false;it.value="";it.reset();it.controls.forEach(c=>{c.disabled=false;});fb.hidden=true;clear();};
      wrap.append(mark);li.append(wrap,fb);return it;
    });
    const check=btn(T("Check my answers","Vérifier mes réponses"),"button-primary"),see=btn(T("Show the answers","Voir les réponses"),"button-outline"),again=btn(T("Start again","Recommencer"),"button-outline");
    see.hidden=again.hidden=true;let revealed=false;
    const report=()=>{const ok=items.filter(x=>x.ok).length;scores[bi]={ok,n:items.length};
      status.textContent=ok===items.length?T(`Well done: ${ok} out of ${ok}.`,`Bravo : ${ok} sur ${ok}.`)
        :revealed?T(`${ok} out of ${items.length}. Read the answers, then start again.`,`${ok} sur ${items.length}. Relis les réponses, puis recommence.`)
        :T(`${ok} out of ${items.length} match the key. Correct the others, or show the answers.`,`${ok} sur ${items.length} correspondent au corrigé. Corrige les autres ou affiche les réponses.`);showTotal();};
    check.addEventListener("click",()=>{
      if(!items.some(x=>x.value.trim())){status.textContent=T("Answer at least one question first.","Réponds d’abord à au moins une question.");return;}
      items.forEach(x=>{x.ok=!!x.value.trim()&&x.test(x.value);if(x.value.trim())x.paint();});
      const all=items.every(x=>x.ok);see.hidden=all;again.hidden=!all;check.hidden=all;if(all)items.forEach(x=>x.reveal());report();
    });
    see.addEventListener("click",()=>{revealed=true;items.forEach(x=>{x.paint();x.reveal();});see.hidden=check.hidden=true;again.hidden=false;report();});
    again.addEventListener("click",()=>{revealed=false;items.forEach(x=>x.clear());check.hidden=false;see.hidden=again.hidden=true;status.textContent="";scores[bi]=null;showTotal();items[0].controls[0].focus();});
    key.classList.add("ex-key");key.before(row,status);
  });
  boxes[boxes.length-1].after(total);showTotal();
});

/* ---- Review cards: 3, 7, 30 then 90 days ---------------------------------------
   jg-review-v2 = {word: {s: step, d: "YYYY-MM-DD" next review}}. A missed word comes back in the same session
   and starts again at step 0. Scores from the first version (jg-review) are carried over once. */
const JGReview=(function(){
  const KEY="jg-review-v2",OLD="jg-review",DAY="jg-review-day",STEPS=[0,3,7,30,90];
  const parse=k=>{try{const v=JSON.parse(localStorage.getItem(k)||"null");return v&&typeof v==="object"&&!Array.isArray(v)?v:null;}catch(e){return null;}};
  const day=(plus=0)=>{const d=new Date();d.setDate(d.getDate()+plus);return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");};
  const save=s=>{try{localStorage.setItem(KEY,JSON.stringify(s));}catch(e){}};
  const load=()=>{let s=parse(KEY);if(s)return s;s={};const old=parse(OLD);if(old)Object.keys(old).forEach(w=>{s[w]={s:Number(old[w])<=2?1:0,d:day()};});if(old)save(s);return s;};
  const due=s=>Object.keys(s).filter(w=>s[w]&&s[w].d<=day());
  const mark=(s,w,ok)=>{const c=s[w]||{s:0};c.s=ok?Math.min(STEPS.length-1,(c.s||0)+1):0;c.d=day(STEPS[c.s]);s[w]=c;save(s);return c;};
  const learnt=s=>Object.values(s).filter(c=>c&&c.s>=3).length;
  const fresh=()=>{const v=parse(DAY);return v&&v.d===day()?v.n:0;};
  const count=()=>{try{localStorage.setItem(DAY,JSON.stringify({d:day(),n:fresh()+1}));}catch(e){}};
  return {load,due,mark,learnt,day,fresh,count,STEPS};
})();

if(typeof document!=="undefined")document.addEventListener("DOMContentLoaded",()=>{
  const card=document.querySelector("[data-flashcard]");
  if(!card||!window.REVIEW_CARDS)return;
  const FR=document.documentElement.lang==="fr",T=(en,fr)=>FR?fr:en,$=s=>document.querySelector(s),NEW=10,MAX=30;
  const all=window.REVIEW_CARDS,scope=$("[data-review-level]"),dir=$("[data-review-dir]"),speak=$("[data-fc-speak]"),panel=$("[data-fc-panel]"),end=$("[data-fc-end]");
  let done={};try{done=JSON.parse(localStorage.getItem("jg-lessons-done-v1")||"{}")||{};}catch(e){}
  const lesson=new URLSearchParams(location.search).get("lesson"),state=JGReview.load();
  if(lesson&&all.some(c=>c.l===lesson)){const o=document.createElement("option");o.value="lesson:"+lesson;o.textContent=T("Lesson ","Leçon ")+lesson.toUpperCase().replace("-"," · ");scope.prepend(o);scope.value=o.value;}
  else if(Object.keys(done).length)scope.value="done";
  let queue=[],cur=null,known=0,seen=0,extra=0;
  const inScope=c=>{const v=scope.value;return v==="all"||(v==="done"?!!done[c.l]:v.startsWith("lesson:")?c.l===v.slice(7):c.lvl===v);};
  const pool=()=>{const m=new Map();all.filter(inScope).forEach(c=>{if(!m.has(c.en))m.set(c.en,c);});return m;};
  const date=iso=>new Date(iso+"T12:00:00").toLocaleDateString(FR?"fr-FR":"en-GB",{day:"numeric",month:"long"});
  const figures=()=>{const p=pool(),due=JGReview.due(state).filter(w=>p.has(w)).length;
    $("[data-fc-due]").textContent=due;$("[data-fc-new]").textContent=[...p.keys()].filter(w=>!state[w]).length;$("[data-fc-learnt]").textContent=[...p.keys()].filter(w=>state[w]&&state[w].s>=3).length;};
  const start=()=>{
    const p=pool(),due=JGReview.due(state).filter(w=>p.has(w)).sort((a,b)=>state[a].d.localeCompare(state[b].d)||state[a].s-state[b].s).slice(0,MAX);
    const room=Math.max(0,NEW+extra-(scope.value.startsWith("lesson:")?0:JGReview.fresh())),fresh=[...p.keys()].filter(w=>!state[w]).slice(0,room);
    queue=due.concat(fresh).map(w=>p.get(w));known=seen=0;next();
  };
  const next=()=>{figures();cur=queue.shift()||null;panel.hidden=!cur;end.hidden=!!cur;if(!cur){finish();return;}
    const en=dir.value==="en";$("[data-fc-meta]").textContent=`${cur.lvl} · ${T("lesson","leçon")} ${cur.n}`+(state[cur.en]?"":" · "+T("new word","nouveau mot"));
    const f=$("[data-fc-front]");f.textContent=en?cur.en:cur.def;f.lang=en?"en":document.documentElement.lang;$("[data-fc-back]").hidden=true;
    speak.dataset.speakText=cur.say||cur.en;if(cur.a)speak.dataset.speakClips=cur.a;else delete speak.dataset.speakClips;speak.hidden=!en;
    $("[data-fc-score]").textContent=T(`${queue.length+1} card${queue.length?"s":""} left in this session.`,`${queue.length+1} carte${queue.length?"s":""} dans cette séance.`);};
  const flip=()=>{if(!cur)return;const back=$("[data-fc-back]"),en=dir.value==="en";if(!back.hidden){back.hidden=true;speak.hidden=!en;return;}
    back.textContent="";const b=document.createElement("b"),p=document.createElement("p"),a=document.createElement("a");b.textContent=en?cur.def:cur.en;b.lang=en?document.documentElement.lang:"en";p.lang="en";p.textContent=cur.ex;
    a.href=cur.url;a.textContent=T("Back to the lesson →","Retour à la leçon →");back.append(b,p,a);back.hidden=false;speak.hidden=false;};
  const finish=()=>{const p=pool(),later=[...p.keys()].filter(w=>state[w]&&state[w].d>JGReview.day()).map(w=>state[w].d).sort(),left=[...p.keys()].some(w=>!state[w]);
    let msg=seen?T(`Session finished: ${known} of ${seen} answers known.`,`Séance terminée : ${known} réponses sues sur ${seen}.`):!p.size?T("No word here yet: finish a lesson or choose a level.","Aucun mot ici pour l’instant : termine une leçon ou choisis un niveau."):T("Nothing to review today.","Rien à revoir aujourd’hui.");
    if(later.length)msg+=" "+T(`Next review: ${date(later[0])}.`,`Prochaine révision : ${date(later[0])}.`);
    $("[data-fc-endtext]").textContent=msg;$("[data-fc-more]").hidden=!left;};
  const mark=ok=>{if(!cur)return;const w=cur.en;if(!state[w])JGReview.count();JGReview.mark(state,w,ok);seen++;if(ok)known++;else queue.splice(Math.min(4,queue.length),0,cur);next();};
  card.addEventListener("click",e=>{if(!e.target.closest("a,button"))flip();});
  card.addEventListener("keydown",e=>{if(e.target===card&&(e.key==="Enter"||e.key===" ")){e.preventDefault();flip();}});
  $("[data-fc-flip]").addEventListener("click",flip);$("[data-fc-know]").addEventListener("click",()=>mark(true));$("[data-fc-again]").addEventListener("click",()=>mark(false));
  $("[data-fc-more]").addEventListener("click",()=>{extra+=NEW;start();});
  scope.addEventListener("change",()=>{extra=0;start();});dir.addEventListener("change",()=>{if(cur){queue.unshift(cur);next();}});
  start();
});

/* ---- Shorter pages: folded levels, days and universes; videos that appear on their publication date ---- */
if(typeof document!=="undefined")document.addEventListener("DOMContentLoaded",()=>{
  const folds=[...document.querySelectorAll("details[data-fold]")];
  const openTarget=()=>{let t=null;try{t=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));}catch(e){}
    if(!t)return;const f=t.closest("details[data-fold]")||t.querySelector("details[data-fold]");if(f&&!f.open){f.open=true;t.scrollIntoView();}};
  if(folds.length){
    openTarget();window.addEventListener("hashchange",openTarget);
    const asked=()=>[...document.querySelectorAll("[data-search],[data-speaking-search]")].some(x=>x.value.trim())||[...document.querySelectorAll("[data-filter],[data-speaking-level],[data-speaking-skill],[data-speaking-status]")].some(x=>x.value!=="all");
    const sync=()=>{if(asked())folds.forEach(f=>{f.open=true;});};
    document.querySelectorAll("[data-search],[data-speaking-search]").forEach(x=>x.addEventListener("input",sync));
    document.querySelectorAll("[data-filter],[data-speaking-level],[data-speaking-skill],[data-speaking-status]").forEach(x=>x.addEventListener("change",sync));
  }
  if(matchMedia("(max-width: 850px)").matches)document.querySelectorAll("details[data-toc-fold]").forEach(d=>{d.open=false;});
  document.querySelectorAll("[data-video-from]").forEach(x=>{
    if(Date.now()<Date.parse(x.dataset.videoFrom))return;
    if(x.dataset.videoBadge){x.textContent=x.dataset.videoBadge;x.classList.remove("lesson-upcoming");x.classList.add("lesson-video");return;}
    const tpl=x.querySelector("template");if(tpl)x.replaceWith(tpl.content.cloneNode(true));
  });
  /* Home: latest video lessons, re-checked against today's date (the page is rebuilt only twice a day). */
  const rv=document.querySelector("[data-recent-videos]");
  if(rv){
    const now=Date.now(),cards=[...rv.querySelectorAll("[data-pub]")];
    const pub=cards.filter(c=>Date.parse(c.dataset.pub)<=now).sort((a,b)=>Date.parse(b.dataset.pub)-Date.parse(a.dataset.pub));
    cards.forEach(c=>{c.hidden=true;});
    pub.slice(0,4).forEach((c,i)=>{c.hidden=false;rv.appendChild(c);c.classList.toggle("is-new",i===0);});
    const nx=document.querySelector("[data-vid-next]");if(nx&&Date.parse(nx.dataset.vidNext)<=now)nx.hidden=true;
  }
});
/* Light YouTube player: the real player loads only when the learner presses play (saves data on small phones). */
if(typeof document!=="undefined")document.addEventListener("click",ev=>{
  const b=ev.target.closest&&ev.target.closest("button.yt-lite[data-yt]");if(!b)return;
  const f=document.createElement("iframe");
  f.src="https://www.youtube.com/embed/"+encodeURIComponent(b.dataset.yt)+"?rel=0&autoplay=1";
  f.title=b.getAttribute("aria-label")||"YouTube";
  f.allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
  f.referrerPolicy="strict-origin-when-cross-origin";f.allowFullscreen=true;
  b.replaceWith(f);f.focus();
});

/* ---- JG's Learning English: print, programme, review cards, news tabs ---- */
document.addEventListener("DOMContentLoaded",()=>{
  const search=document.querySelector("[data-search]");
  search?.addEventListener("input",()=>{if(search.value.trim())document.querySelectorAll(".soon-list").forEach(d=>d.open=true);});
  document.querySelectorAll("[data-print]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("details.answer").forEach(d=>d.open=true);window.print();}));

  const tabs=[...document.querySelectorAll("[data-tab]")];
  if(tabs.length){
    const news=[...document.querySelectorAll("[data-pays]")],empty=document.querySelector("[data-news-empty]");
    const select=k=>{tabs.forEach(t=>t.setAttribute("aria-selected",String(t.dataset.tab===k)));let n=0;news.forEach(x=>{const ok=k==="all"||x.dataset.pays===k;x.hidden=!ok;if(ok)n++;});const older=document.querySelector("[data-news-older]");if(older)older.hidden=k==="all"||!older.querySelector("[data-pays]:not([hidden])");
      let shown=0;document.querySelectorAll("[data-news-day]").forEach((d,i)=>{const any=!!d.querySelector("[data-pays]:not([hidden])");d.hidden=!any;if(k!=="all")d.open=true;else d.open=i===0;if(any)shown++;});
      if(older&&!older.hidden)shown++;if(empty)empty.hidden=document.querySelector("[data-news-day]")?shown>0:n>0;try{localStorage.setItem("jg-pays",k);}catch(e){}};
    tabs.forEach(t=>t.addEventListener("click",()=>select(t.dataset.tab)));
    let s="all";try{s=localStorage.getItem("jg-pays")||"all";}catch(e){}
    select(tabs.some(t=>t.dataset.tab===s)?s:"all");
  }
});


/* Speak catalogue and first practice activities. Browser voice is generated,
   not a recorded speaker. Learner notes are saved only on explicit action. */
document.addEventListener("DOMContentLoaded",()=>{

  const siteSearch=document.querySelector("[data-site-search]");
  const siteResults=document.querySelector("[data-site-search-results]");
  if(siteSearch&&siteResults){
    /* The index is a separate JSON file, fetched once, only when the learner opens the search. */
    const root=siteSearch.dataset.searchRoot||"";
    let index=null,loading=null;
    const load=()=>loading||(loading=fetch(root+"search-index.json").then(r=>r.ok?r.json():[]).catch(()=>[]).then(d=>{index=Array.isArray(d)?d:[];return index;}));
    const details=siteSearch.closest("details");
    if(details)details.addEventListener("toggle",()=>{if(details.open)load();});
    siteSearch.addEventListener("focus",load);
    const render=()=>{
      const q=siteSearch.value.trim().toLocaleLowerCase();
      siteResults.replaceChildren();
      if(q.length<2)return;
      if(!index){load().then(render);return;}
      const matches=index.filter(item=>
        (item.title+" "+item.description+" "+item.keywords).toLocaleLowerCase().includes(q)
      ).slice(0,10);
      if(!matches.length){
        const empty=document.createElement("p");
        empty.textContent=document.documentElement.lang==="fr"?"Aucun résultat.":"No results.";
        siteResults.append(empty);return;
      }
      matches.forEach(item=>{
        const link=document.createElement("a");
        link.href=root+item.url;
        const kind=document.createElement("small");
        kind.textContent=item.kind;
        const title=document.createElement("strong");
        title.textContent=item.title;
        const desc=document.createElement("span");
        desc.textContent=item.description;
        link.append(kind,title,desc);
        siteResults.append(link);
      });
    };
    siteSearch.addEventListener("input",render);
  }

  /* Listen buttons: recorded Kokoro clips (one per sentence) with browser speech as fallback.
     A second click stops; "repeat" mode leaves a pause after each sentence for the learner to repeat. */
  (function(){
    const buttons=[...document.querySelectorAll("[data-speak-text]")];
    if(!buttons.length)return;
    const FR=document.documentElement.lang==="fr";
    const siteJs=document.querySelector('script[src$="assets/js/site.js"]');
    const audioBase=siteJs?siteJs.getAttribute("src").replace(/js\/site\.js$/,"audio/"):"assets/audio/";
    const synth="speechSynthesis" in window?window.speechSynthesis:null;
    const GOOD=/natural|neural|premium|enhanced|online|google uk english|google us english|sonia|libby|ryan|serena|daniel|kate|arthur|martha|samantha|ava|aria|jenny/i;
    let voice=null;
    const pickVoice=()=>{if(!synth)return;const en=synth.getVoices().filter(v=>/^en[-_]/i.test(v.lang));
      const score=v=>(GOOD.test(v.name)?4:0)+(/^en[-_]GB/i.test(v.lang)?2:0)+(v.localService?0:1);
      voice=en.sort((x,y)=>score(y)-score(x))[0]||null;};
    if(synth){pickVoice();synth.addEventListener?.("voiceschanged",pickVoice);}
    let run=0,current=null;const player=new Audio();player.preload="auto";
    const label=(btn,txt)=>{const t=btn.querySelector("[data-speak-label]");if(t)t.textContent=txt;else btn.textContent=txt;};
    const restore=btn=>{if(!btn)return;btn.innerHTML=btn.dataset.speakHtml;btn.setAttribute("aria-pressed","false");btn.classList.remove("is-playing");};
    const stop=()=>{run++;player.pause();if(synth)synth.cancel();restore(current);current=null;};
    const wait=ms=>new Promise(r=>setTimeout(r,ms));
    /* One audio element reused for every clip: phones only allow sound from an element started by a tap,
       so creating a new Audio() per sentence went silent after the first clips. */
    const playClip=(id,my)=>new Promise(res=>{const t0=Date.now();
      player.onended=()=>res(Date.now()-t0);player.onerror=()=>res(-1);
      player.src=audioBase+id+".mp3";const pr=player.play();if(pr&&pr.catch)pr.catch(()=>{if(run===my)res(-1);});});
    const speakText=(text,rate)=>new Promise(res=>{if(!synth)return res(-1);const u=new SpeechSynthesisUtterance(text);
      u.lang=voice?voice.lang:"en-GB";if(voice)u.voice=voice;u.rate=rate;const t0=Date.now();u.onend=()=>res(Date.now()-t0);u.onerror=()=>res(-1);synth.speak(u);});
    const split=text=>text.split(/(?<=[.!?…])\s+/).filter(x=>/[A-Za-z]/.test(x));
    buttons.forEach(btn=>{
      btn.dataset.speakHtml=btn.innerHTML;btn.setAttribute("aria-pressed","false");
      btn.addEventListener("click",async()=>{
        if(current===btn){stop();return;}
        stop();const my=run;current=btn;btn.classList.add("is-playing");btn.setAttribute("aria-pressed","true");
        const short=btn.classList.contains("phrase-audio");
        const playing=short?"■":(FR?"■ Arrêter":"■ Stop");label(btn,playing);
        const repeat=btn.dataset.speakMode==="repeat";
        const parts=split(btn.dataset.speakText),clips=(btn.dataset.speakClips||"").split(" ").filter(Boolean);
        const rate=Math.max(.65,Math.min(1.15,Number(btn.dataset.speakRate)||.9));
        if(!clips.length&&!synth){label(btn,FR?"Audio indisponible dans ce navigateur":"Audio not available in this browser");current=null;return;}
        const steps=clips.length?clips.length:parts.length;
        for(let i=0;i<steps&&run===my;i++){
          let ms=clips.length?await playClip(clips[i],my):-1;
          if(ms<0&&run===my){ms=await speakText(clips.length&&clips.length!==parts.length?(i===0?parts.join(" "):""):parts[i],rate);if(clips.length&&clips.length!==parts.length&&i===0)break;}
          if(run!==my)return;
          if(repeat){label(btn,FR?"🎙 À toi : répète":"🎙 Your turn: repeat");await wait(Math.max(1500,ms*1.4+600));if(run!==my)return;label(btn,playing);}
          else if(i<steps-1)await wait(250);
        }
        if(run===my){restore(btn);current=null;}
      });
    });
    window.addEventListener("pagehide",stop);
  })();


  const levelBar=document.querySelector('[data-studio-levels]');
  if(levelBar){
    const buttons=[...levelBar.querySelectorAll('[data-studio-level]')],key='jg-studio-level-v1';
    const show=lv=>{
      document.querySelectorAll('.studio-card[data-level]').forEach(card=>{card.hidden=!(lv==='all'||card.dataset.level===lv||card.dataset.level==='ALL');});
      buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.studioLevel===lv)));
    };
    let start='A1';try{start=localStorage.getItem(key)||'A1';}catch(e){}
    if(!buttons.some(b=>b.dataset.studioLevel===start))start='A1';
    buttons.forEach(b=>b.addEventListener('click',()=>{show(b.dataset.studioLevel);try{localStorage.setItem(key,b.dataset.studioLevel);}catch(e){}}));
    levelBar.hidden=false;show(start);
  }
  const studioCards=[...document.querySelectorAll('.studio-card[data-activity-id]')];
  if(studioCards.length){
    const progressKey='jg-studio-progress-v1',checklistKey='jg-studio-checklists-v1',vocabKey='jg-studio-vocab-drafts-v1';
    const readStore=key=>{try{const value=JSON.parse(localStorage.getItem(key)||'{}');return value&&typeof value==='object'&&!Array.isArray(value)?value:{};}catch(e){return {};}};
    const progress=readStore(progressKey),checklists=readStore(checklistKey),vocabDrafts=readStore(vocabKey);
    const storageNote=document.querySelector('[data-studio-storage-status]');
    let storageAvailable=true;try{localStorage.setItem('jg-studio-storage-check','1');localStorage.removeItem('jg-studio-storage-check');}catch(e){storageAvailable=false;}
    if(storageNote&&!storageAvailable)storageNote.textContent=document.documentElement.lang==='fr'?'Le stockage de ce navigateur est indisponible : la progression ne sera pas conservée après fermeture.':'Browser storage is unavailable; progress will not persist after closing this page.';
    const saveStore=(key,value)=>{try{localStorage.setItem(key,JSON.stringify(value));return true;}catch(e){if(storageNote)storageNote.textContent=document.documentElement.lang==='fr'?'Impossible d’enregistrer la progression dans ce navigateur.':'Could not save progress in this browser.';return false;}};
    const completedCount=()=>studioCards.filter(card=>progress[card.dataset.activityId]?.completed).length;
    const renderStudioProgress=()=>{
      studioCards.forEach(card=>{
        const done=!!progress[card.dataset.activityId]?.completed;
        card.dataset.activityState=done?'completed':'incomplete';
        const status=card.querySelector('[data-activity-status]');
        if(status){status.textContent=done?(document.documentElement.lang==='fr'?'Terminée sur cet appareil':'Completed on this device'):(document.documentElement.lang==='fr'?'Pas encore terminée':'Not completed yet');status.dataset.state=done?'completed':'incomplete';}
        const button=card.querySelector('[data-complete-activity]');
        if(button&&done){button.disabled=true;button.textContent=document.documentElement.lang==='fr'?'Activité terminée':'Activity completed';}
      });
      const count=completedCount(),label=document.querySelector('[data-studio-progress-count]'),bar=document.querySelector('[data-studio-progress-bar]');
      if(label)label.textContent=count+' / '+studioCards.length;
      if(bar)bar.value=count;
    };
    const completeStudioActivity=id=>{
      if(!id||progress[id]?.completed)return;
      progress[id]={completed:true,completedAt:new Date().toISOString()};
      saveStore(progressKey,progress);
      renderStudioProgress();
    };
    document.addEventListener('studio:complete',event=>completeStudioActivity(event.detail?.id));
    const evaluateCompletion=card=>{
      const button=card.querySelector('[data-complete-activity]');
      if(!button||progress[card.dataset.activityId]?.completed)return;
      let ready=false;
      const rule=card.dataset.completionRule;
      if(rule==='self_check_all'||rule==='saved_draft_word_range_and_self_check'){
        const checklist=card.querySelector('[data-activity-checklist]');
        const checks=checklist?[...checklist.querySelectorAll('input[type="checkbox"]')]:[];
        ready=checks.length>0&&checks.every(input=>input.checked);
      }
      if(rule==='saved_draft_word_range_and_self_check'){
        const field=card.querySelector('[data-draft-field]'),counter=field&&document.querySelector('[data-word-count="'+field.id+'"]');
        const count=field?(field.value.trim().match(/\S+/g)||[]).length:0,min=counter?Number(counter.dataset.minWords)||0:0,max=counter?Number(counter.dataset.maxWords)||70:70;
        ready=ready&&!!field&&field.dataset.draftSaved==='true'&&count>=min&&count<=max;
      }
      if(rule==='learner_example_min_4_words_and_self_check'){
        const field=card.querySelector('[data-vocab-sentence]'),count=field?(field.value.trim().match(/\S+/g)||[]).length:0;
        const checklist=card.querySelector('[data-activity-checklist]');
        const checks=checklist?[...checklist.querySelectorAll('input[type="checkbox"]')]:[];
        ready=count>=4&&checks.length>0&&checks.every(input=>input.checked);
      }
      if(rule==='manual_review_confirmation')ready=true;
      button.disabled=!ready;
    };
    studioCards.forEach(card=>{
      const id=card.dataset.activityId,checklist=card.querySelector('[data-activity-checklist]');
      if(checklist){
        const checks=[...checklist.querySelectorAll('input[type="checkbox"]')],saved=Array.isArray(checklists[id])?checklists[id]:[];
        checks.forEach((input,index)=>{input.checked=saved[index]===true;input.addEventListener('change',()=>{checklists[id]=checks.map(item=>item.checked);saveStore(checklistKey,checklists);evaluateCompletion(card);});});
      }
      const vocab=card.querySelector('[data-vocab-sentence]');
      if(vocab){vocab.value=typeof vocabDrafts[id]==='string'?vocabDrafts[id]:'';vocab.addEventListener('input',()=>{vocabDrafts[id]=vocab.value;saveStore(vocabKey,vocabDrafts);evaluateCompletion(card);});}
      const draft=card.querySelector('[data-draft-field]');
      if(draft){draft.addEventListener('input',()=>{draft.dataset.draftSaved='false';evaluateCompletion(card);});draft.addEventListener('studio:draft-loaded',()=>evaluateCompletion(card));}
      const completeButton=card.querySelector('[data-complete-activity]');
      if(completeButton)completeButton.addEventListener('click',()=>{evaluateCompletion(card);if(!completeButton.disabled)completeStudioActivity(id);});
      evaluateCompletion(card);
    });
    renderStudioProgress();
  }

  document.querySelectorAll("[data-check-quiz]").forEach(button=>{
    button.addEventListener("click",()=>{
      const key=button.dataset.checkQuiz;
      const chosen=document.querySelector('input[name="'+key+'"]:checked');
      const feedback=document.querySelector('[data-quiz-feedback="'+key+'"]');
      if(!feedback)return;
      if(!chosen){
        feedback.textContent=document.documentElement.lang==="fr"?"Choisis une réponse avant de vérifier.":"Choose an answer before checking.";
        feedback.dataset.state="incomplete";
        return;
      }
      const correct=chosen.value===button.dataset.answer;
      feedback.textContent=correct
        ?(button.dataset.correctFeedback||(document.documentElement.lang==="fr"?"Bonne réponse. Tu peux maintenant révéler la transcription et approfondir.":"Correct. You can now reveal the transcript and explore further."))
        :(button.dataset.retryFeedback||(document.documentElement.lang==="fr"?"Pas tout à fait. Réessaie en te concentrant sur le sens général.":"Not quite. Try again and focus on the overall meaning."));
      feedback.dataset.state=correct?"correct":"retry";
      if(correct){const card=button.closest('.studio-card[data-activity-id]');if(card)document.dispatchEvent(new CustomEvent('studio:complete',{detail:{id:card.dataset.activityId}}));}
    });
  });

  document.querySelectorAll("[data-draft-field]").forEach(field=>{
    const key=field.dataset.draftField;
    const counter=document.querySelector('[data-word-count="'+key+'"]');
    const updateCount=()=>{
      const count=(field.value.trim().match(/\S+/g)||[]).length;
      if(counter){
        const min=Number(counter.dataset.minWords)||0;
        const max=Number(counter.dataset.maxWords)||70;
        counter.textContent=counter.dataset.label
          ?counter.dataset.label.replace("{count}",count)
          :(document.documentElement.lang==="fr"
            ?count+" / "+max+" mots · objectif : "+min+"–"+max
            :count+" / "+max+" words · target: "+min+"–"+max);
        counter.dataset.state=count===0?"empty":count<min?"below":count>max?"above":"in-range";
      }
    };
    try{const saved=localStorage.getItem("jg-writing-"+key);field.value=saved||"";field.dataset.draftSaved=saved!==null?"true":"false";}catch(e){field.dataset.draftSaved="false";}
    updateCount();
    field.dispatchEvent(new Event("studio:draft-loaded"));
    field.addEventListener("input",()=>{field.dataset.draftSaved="false";updateCount();});
  });

  const search=document.querySelector("[data-speaking-search]");
  const level=document.querySelector("[data-speaking-level]");
  const skill=document.querySelector("[data-speaking-skill]");
  const status=document.querySelector("[data-speaking-status]");
  if(search&&level&&skill&&status){
    const cards=[...document.querySelectorAll("[data-topic-card]")];
    const empty=document.querySelector("[data-speaking-empty]");
    const apply=()=>{
      let visible=0;
      cards.forEach(card=>{
        const q=search.value.trim().toLocaleLowerCase();
        const textMatch=!q||card.dataset.topicSearch.includes(q);
        const levelMatch=level.value==="all"||card.dataset.topicLevels.split(",").includes(level.value);
        const skillMatch=skill.value==="all"||card.dataset.topicSkills.split(",").includes(skill.value);
        const statusMatch=status.value==="all"||card.dataset.topicStatus===status.value;
        card.hidden=!(textMatch&&levelMatch&&skillMatch&&statusMatch);
        if(!card.hidden)visible++;
      });
      document.querySelectorAll("section[id^='universe-']").forEach(section=>{
        section.hidden=!section.querySelector("[data-topic-card]:not([hidden])");
      });
      if(empty)empty.hidden=visible>0;
    };
    search.addEventListener("input",apply);
    [level,skill,status].forEach(control=>control.addEventListener("change",apply));
    apply();
  }

  /* Role-play in two attempts: the checklist is built when a unit is first opened, so the page stays light. */
  document.querySelectorAll("[data-roleplay]").forEach((box,n)=>{
    const FR=document.documentElement.lang==="fr",lv=box.dataset.roleplay,unit=box.closest("details");
    const el=(tag,text,cls)=>{const x=document.createElement(tag);if(text)x.textContent=text;if(cls)x.className=cls;return x;};
    const build=()=>{
      if(box.childElementCount)return;
      const rules=FR?["J’ai suivi la situation jusqu’au bout.","J’ai utilisé au moins trois expressions de l’unité.","J’ai appliqué le point de grammaire de l’unité.","J’ai donné des détails précis (heure, lieu, exemple…).","J’ai posé au moins une question."]
        :["I followed the situation to the end.","I used at least three expressions from the unit.","I used the grammar point of the unit.","I gave precise details (a time, a place, an example…).","I asked at least one question."];
      rules.push(lv==="A1"||lv==="A2"?(FR?"J’ai vérifié mes petits mots et mes terminaisons : a, an, the, -s.":"I checked the small words and endings: a, an, the, -s."):(FR?"Je me suis corrigé d’un mot, sans m’arrêter.":"I corrected myself in one word, without stopping."));
      rules.push(FR?"J’ai répondu à la question surprise, puis je suis revenu au sujet.":"I answered the surprise question, then came back to the subject.");
      const last=rules.length-1,wrap=el("div","","table-wrap"),table=el("table","","words roleplay-table"),head=el("tr"),body=el("tbody"),thead=el("thead");
      [FR?"Fais le point":"Check yourself",FR?"Essai 1":"Attempt 1",FR?"Essai 2":"Attempt 2"].forEach(h=>{const th=el("th",h);th.scope="col";head.append(th);});
      thead.append(head);
      rules.forEach((r,i)=>{const tr=el("tr"),th=el("th",r);th.scope="row";tr.append(th);
        [1,2].forEach(k=>{const td=el("td");if(i===last&&k===1)td.textContent="—";else{const c=el("input");c.type="checkbox";c.dataset.attempt=k;c.setAttribute("aria-label",(FR?"Essai ":"Attempt ")+k+(FR?" : ":": ")+r);td.append(c);}tr.append(td);});
        body.append(tr);});
      table.append(thead,body);wrap.append(table);
      const score=el("p","","roleplay-score");score.setAttribute("aria-live","polite");
      const update=()=>{const c=k=>table.querySelectorAll('input[data-attempt="'+k+'"]:checked').length,a=c(1),b=c(2);
        score.textContent=!a&&!b?"":(FR?"Essai 1 : ":"Attempt 1: ")+a+" / "+last+" · "+(FR?"Essai 2 : ":"Attempt 2: ")+b+" / "+(last+1)+(b>a?(FR?". Tu progresses !":". You are improving!"):"");};
      table.addEventListener("change",update);
      const bank=[...document.querySelectorAll('[data-surprise="'+lv+'"]')],back=document.querySelector('[data-return="'+lv+'"]');
      const ask=el("button",FR?"🎲 Écouter une question surprise":"🎲 Hear a surprise question","button button-outline"),show=el("details","","roleplay-question"),text=el("p");
      ask.type="button";text.lang="en";show.hidden=true;show.append(el("summary",FR?"Voir la question":"Show the question"),text);
      let i=n%Math.max(1,bank.length);
      ask.addEventListener("click",()=>{if(!bank.length)return;const b=bank[i++%bank.length];text.textContent=b.dataset.speakText;show.open=false;show.hidden=false;b.click();});
      const tip=el("p",FR?"Pour revenir à ton sujet : ":"To come back to your subject: "),tipEn=el("span",back?back.textContent:"");tipEn.lang="en";tip.append(tipEn);
      const buy=document.querySelector('[data-buy="'+lv+'"]'),tip2=el("p",FR?"Pour gagner du temps : ":"To win time: "),tip2En=el("span",buy?buy.textContent:"");tip2En.lang="en";tip2.append(tip2En);
      box.append(wrap,score,ask,show,tip,tip2);
    };
    if(!unit||unit.open)build();else unit.addEventListener("toggle",build,{once:true});
  });

  document.querySelectorAll("[data-save-response]").forEach(button=>{
    const key=button.dataset.saveResponse;
    const field=document.getElementById("response-"+key);
    const feedback=document.querySelector('[data-save-feedback="'+key+'"]');
    try{if(field)field.value=localStorage.getItem("jg-speaking-"+key)||"";}catch(e){}
    button.addEventListener("click",()=>{
      try{localStorage.setItem("jg-speaking-"+key,field?.value||"");if(feedback)feedback.textContent=document.documentElement.lang==="fr"?"Enregistré sur cet appareil.":"Saved on this device.";}
      catch(e){if(feedback)feedback.textContent=document.documentElement.lang==="fr"?"Impossible d’enregistrer dans ce navigateur.":"Could not save in this browser.";}
    });
  });


  document.querySelectorAll("[data-complete-unit]").forEach(button=>{
    const key=button.dataset.completeUnit;
    const feedback=document.querySelector('[data-complete-feedback="'+key+'"]');
    const storageKey="jg-speaking-complete-"+key;
    const refresh=()=>{
      let done=false;try{done=localStorage.getItem(storageKey)==="1";}catch(e){}
      button.textContent=done?button.dataset.completedLabel:button.dataset.completeLabel;
      button.setAttribute("aria-pressed",String(done));
      if(feedback)feedback.textContent=done?(document.documentElement.lang==="fr"?"Progression enregistrée sur cet appareil.":"Progress saved on this device."):"";
    };
    refresh();
    button.addEventListener("click",()=>{
      let done=false;try{done=localStorage.getItem(storageKey)==="1";localStorage.setItem(storageKey,done?"0":"1");}catch(e){}
      refresh();
    });
  });

  document.querySelectorAll("[data-writing-save]").forEach(button=>{
    const key=button.dataset.writingSave,field=document.getElementById(key);
    const feedback=document.querySelector('[data-writing-feedback="'+key+'"]');
    try{if(field){const saved=localStorage.getItem("jg-writing-"+key);field.value=saved||"";field.dataset.draftSaved=saved!==null?"true":"false";}}catch(e){if(field)field.dataset.draftSaved="false";}
    button.addEventListener("click",()=>{
      try{localStorage.setItem("jg-writing-"+key,field?.value||"");if(field){field.dataset.draftSaved="true";field.dispatchEvent(new Event("studio:draft-loaded"));}if(feedback)feedback.textContent=document.documentElement.lang==="fr"?"Brouillon enregistré sur cet appareil.":"Draft saved on this device.";}
      catch(e){if(feedback)feedback.textContent=document.documentElement.lang==="fr"?"Impossible d’enregistrer dans ce navigateur.":"Could not save in this browser."; }
    });
  });
});

/* ---- My space: lesson finished, resume, local dashboard (browser only; synced by account.js when signed in) ---- */
(function(){
  const FR=document.documentElement.lang==="fr",LESSONS="jg-lessons-done-v1",LAST="jg-last-lesson-v1";
  const ls=()=>{try{return window.localStorage;}catch(e){return null;}};
  const read=k=>{try{const v=JSON.parse(ls()?.getItem(k)||"{}");return v&&typeof v==="object"&&!Array.isArray(v)?v:{};}catch(e){return {};}};
  const done=document.querySelector("[data-lesson-done]");
  if(done){
    const id=done.dataset.lessonDone,btn=done.querySelector("[data-lesson-done-btn]");
    try{ls()?.setItem(LAST,JSON.stringify({id,at:new Date().toISOString()}));}catch(e){}
    const note=done.querySelector("[data-lesson-done-note]"),signedIn=()=>{try{return !!ls()?.getItem("sb-fowrmohjqkufxujvucdy-auth-token");}catch(e){return false;}};
    const paint=()=>{if(read(LESSONS)[id]){btn.textContent=btn.dataset.labelDone;btn.disabled=true;done.dataset.state="done";if(note)note.hidden=signedIn();}};
    btn.addEventListener("click",()=>{const d=read(LESSONS);if(!d[id]){d[id]=new Date().toISOString();try{ls()?.setItem(LESSONS,JSON.stringify(d));}catch(e){return;}}paint();document.dispatchEvent(new CustomEvent("lesson:complete",{detail:{id}}));});
    paint();
  }
  const dash=document.querySelector("[data-space-dashboard]");
  if(!dash)return;
  const render=()=>{
    const s=ls(),set=(k,v)=>{const el=dash.querySelector('[data-space="'+k+'"]');if(el)el.textContent=String(v);};
    const studio=read("jg-studio-progress-v1"),cards=JGReview.load(),exercises=read("jg-exercises-v1"),keys=[];
    if(s)for(let i=0;i<s.length;i++)keys.push(s.key(i));
    set("lessons",Object.keys(read(LESSONS)).filter(k=>window.SPACE_LESSONS&&window.SPACE_LESSONS[k]).length);
    set("studios",Object.values(studio).filter(v=>v&&v.completed).length);
    set("speak",keys.filter(k=>k.startsWith("jg-speaking-complete-")&&s.getItem(k)==="1").length);
    set("review",JGReview.learnt(cards));
    set("review-hard",JGReview.due(cards).length);
    set("exercises",Object.values(exercises).reduce((n,x)=>n+(Number(x&&x.ok)||0),0));
    set("drafts",keys.filter(k=>k.startsWith("jg-writing-")&&(s.getItem(k)||"").trim()).length);
    const last=read(LAST),info=window.SPACE_LESSONS&&window.SPACE_LESSONS[last.id],p=dash.querySelector("[data-space-resume]");
    if(info&&p){p.textContent="";const a=document.createElement("a");a.className="button button-primary";a.href="../lessons/"+last.id+"/";a.textContent=(FR?"Reprendre : ":"Resume: ")+info[0]+" · "+info[1]+" →";p.append(a);
      if(read(LESSONS)[last.id]){const m=document.createElement("span");m.className="muted";m.textContent=FR?"  (déjà terminée)":"  (already finished)";p.append(m);}}
    const L=window.SPACE_LESSONS||{},doneMap=read(LESSONS),ids=Object.keys(L),doneIds=ids.filter(k=>doneMap[k]);
    dash.querySelectorAll("[data-space-level]").forEach(box=>{const code=box.dataset.spaceLevel,all=ids.filter(k=>L[k][2]===code),n=all.filter(k=>doneMap[k]).length;
      box.querySelector("[data-space-level-done]").textContent=String(n);const bar=box.querySelector("[data-space-level-bar]");bar.style.width=(all.length?Math.round(100*n/all.length):0)+"%";box.querySelector('[role="progressbar"]').setAttribute("aria-valuenow",String(n));});
    const list=dash.querySelector("[data-space-done]"),empty=dash.querySelector("[data-space-done-empty]");
    if(list){list.textContent="";doneIds.sort((x,y)=>String(doneMap[y]).localeCompare(String(doneMap[x]))).slice(0,12).forEach(k=>{const li=document.createElement("li"),a=document.createElement("a");a.href="../lessons/"+k+"/";a.textContent=L[k][0]+" · "+L[k][1];li.append(a);list.append(li);});
      if(empty)empty.hidden=doneIds.length>0;}
    const nx=dash.querySelector("[data-space-next]");
    if(nx){const start=Math.max(0,ids.indexOf(last.id));const next=ids.slice(start).concat(ids).find(k=>!doneMap[k]&&k!==(doneMap[last.id]?null:last.id));
      if(next){nx.textContent="";const a=document.createElement("a");a.className="button button-outline";a.href="../lessons/"+next+"/";a.textContent=L[next][0]+" · "+L[next][1]+" →";nx.append(a);}}
    const auth=dash.querySelector("[data-space-auth]");
    if(auth){let signed=false;try{signed=!!ls()?.getItem("sb-fowrmohjqkufxujvucdy-auth-token");}catch(e){}
      auth.hidden=false;auth.textContent="";auth.dataset.state=signed?"ok":"warn";
      const a=document.createElement("a");a.href="../account/";
      if(signed){auth.append(FR?"✓ Connecté·e : ta progression est sauvegardée sur tous tes appareils. ":"✓ Signed in: your progress is saved on all your devices. ");a.textContent=FR?"Mon compte →":"My account →";}
      else{auth.append(FR?"⚠ Ta progression n’est enregistrée que sur cet appareil. ":"⚠ Your progress is only saved on this device. ");a.textContent=FR?"Se connecter pour la sauvegarder →":"Sign in to save it →";}
      auth.append(a);}
  };
  render();document.addEventListener("account:synced",render);
})();

/* ---- Installable app: service worker, install button, bottom bar and "today" card (source: tools/app/app.js) ----
   html.is-app is set in the page head when the site is opened from its icon. The anonymous count (see "Counting") is sent only after a yes. */
(function(){
  const html=document.documentElement,FR=html.lang==="fr",IN_APP=html.classList.contains("is-app");
  const siteJs=document.querySelector('script[src$="js/site.js"]');
  if(!siteJs)return;
  const ROOT=new URL("../../",siteJs.src).href,HOME=ROOT+(FR?"":"en/");
  const store={get(k){try{return localStorage.getItem(k);}catch(e){return null;}},set(k,v){try{localStorage.setItem(k,v);}catch(e){}}};
  const json=k=>{try{const v=JSON.parse(store.get(k)||"{}");return v&&typeof v==="object"&&!Array.isArray(v)?v:{};}catch(e){return {};}};
  const el=(tag,cls,text)=>{const x=document.createElement(tag);if(cls)x.className=cls;if(text)x.textContent=text;return x;};

  /* The icon always opens the French home page: go to the English one if that is the version in use. */
  const launched=new URLSearchParams(location.search).has("app");
  if(launched&&FR&&store.get("jg-app-lang")==="en"){location.replace(ROOT+"en/");return;}
  store.set("jg-app-lang",FR?"fr":"en");

  const warm=()=>{ // in the app, the pages used every day are ready offline after the first launch
    if(!IN_APP||navigator.connection?.saveData||store.get("jg-app-warm")===html.lang)return;
    Promise.all(["","review/","space/","lessons/"].map(p=>fetch(HOME+p).then(r=>{if(!r.ok)throw 0;return r.text();}))).then(()=>store.set("jg-app-warm",html.lang)).catch(()=>{});
  };
  const first=()=>{fetch(location.href).catch(()=>{});warm();}; // the page read during the very first visit is saved too
  if("serviceWorker" in navigator&&(location.protocol==="https:"||location.hostname==="localhost")){
    addEventListener("load",()=>{navigator.serviceWorker.register(ROOT+"sw.js",{scope:ROOT,updateViaCache:"none"}).then(()=>navigator.serviceWorker.ready).then(()=>{
      if(navigator.serviceWorker.controller)warm();else navigator.serviceWorker.addEventListener("controllerchange",first,{once:true});}).catch(()=>{});});
  }

  /* Install buttons: the phone's own window when it exists (Chrome, Edge, Samsung), the explained steps otherwise. */
  let ask=null;
  const done=()=>document.querySelectorAll("[data-install-done]").forEach(x=>{x.hidden=false;});
  addEventListener("beforeinstallprompt",ev=>{ev.preventDefault();ask=ev;document.querySelectorAll("[data-install-now]").forEach(x=>{x.hidden=false;});});
  addEventListener("appinstalled",()=>{ask=null;document.querySelectorAll("[data-install-now]").forEach(x=>{x.hidden=true;});done();});
  document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("[data-install]");if(!b||!ask)return;ev.preventDefault();const a=ask;ask=null;a.prompt();
    a.userChoice.then(c=>{if(c.outcome!=="accepted")document.querySelectorAll("[data-install-now]").forEach(x=>{x.hidden=true;});});});
  const ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1),android=/Android/.test(navigator.userAgent);
  const mine=document.querySelector('[data-install-steps="'+(ios?"ios":android?"android":"computer")+'"]');
  if(mine){mine.parentNode.prepend(mine);mine.open=true;}

  /* Offline page: the pages already saved on this phone. */
  const list=document.querySelector("[data-offline-list]");
  if(list&&"caches" in window)(async()=>{
    const c=await caches.open("jgle-pages-1"),keys=(await c.keys()).map(r=>r.url).filter(u=>u.startsWith(HOME)&&(!FR||!u.startsWith(ROOT+"en/"))&&u.endsWith("/")&&!/\/(offline|app)\/$/.test(u)).reverse();
    for(const u of keys.slice(0,60)){const text=await (await c.match(u)).text(),m=/<title>([^<]*)<\/title>/.exec(text);if(!m)continue;
      const a=el("a","",u===HOME?(FR?"Accueil":"Home"):new DOMParser().parseFromString(m[1],"text/html").documentElement.textContent.replace(/ — JG['’]s Learning English$/,"")),li=el("li");a.href=u;li.append(a);list.append(li);}
    const none=document.querySelector("[data-offline-empty]");if(none)none.hidden=list.children.length>0;
  })().catch(()=>{});
  document.querySelector("[data-offline-retry]")?.addEventListener("click",()=>{const u=new URL(ROOT+(new URLSearchParams(location.search).get("from")||""));location.href=u.href.startsWith(ROOT)?u.href:HOME;});

  /* Counting: only if the learner said yes (jg-app-count = {ok, since, sent}). The dates stay on the phone; what leaves it is
     one word among installed, back_1, back_7, back_30, each sent once and added to a total per day (tools/app/app_counts.sql). */
  const COUNT="jg-app-count",DAYS={back_1:1,back_7:7,back_30:30};
  const counting=()=>{const c=json(COUNT);return typeof c.ok==="boolean"?c:null;};
  const preview=/\.jg-s-learning-english\.pages\.dev$/.test(location.hostname); // trial addresses never count
  const count=async()=>{const c=counting();if(!IN_APP||!c||!c.ok||preview||!navigator.onLine)return;
    const age=(Date.now()-Date.parse(c.since))/864e5;
    for(const ev of ["installed",...Object.keys(DAYS).filter(k=>age>=DAYS[k])]){if((c.sent||[]).includes(ev))continue;
      const r=await fetch("https://fowrmohjqkufxujvucdy.supabase.co/rest/v1/rpc/app_count",{method:"POST",credentials:"omit",referrerPolicy:"no-referrer",headers:{apikey:"sb_publishable_ySV0X4QP1PeW4bG1J5I87w_E-7Jzx1p","Content-Type":"application/json"},body:JSON.stringify({p_event:ev})});
      if(!r.ok)return;const now=counting();if(!now||!now.ok)return;now.sent=[...(now.sent||[]),ev];c.sent=now.sent;store.set(COUNT,JSON.stringify(now));}};
  const choose=ok=>{const c=counting()||{};store.set(COUNT,JSON.stringify(ok?{ok,since:c.since||new Date().toISOString(),sent:c.sent||[]}:{ok,since:c.since,sent:c.sent}));paintChoice();if(ok)count().catch(()=>{});};
  const choice=document.querySelector("[data-app-count]");
  const paintChoice=()=>{if(!choice)return;const c=counting(),on=!!(c&&c.ok);choice.hidden=!(IN_APP||c);
    choice.querySelector("[data-app-count-state]").textContent=on?(FR?"Tu as accepté d’être compté·e.":"You agreed to be counted."):(FR?"Tu n’es pas compté·e.":"You are not counted.");
    choice.querySelector("button").textContent=on?(FR?"Ne plus me compter":"Stop counting me"):(FR?"Accepter d’être compté·e":"Agree to be counted");};
  choice?.querySelector("button").addEventListener("click",()=>choose(!(counting()||{}).ok));
  paintChoice();

  if(!IN_APP)return;
  document.querySelector('meta[name="viewport"]')?.setAttribute("content","width=device-width,initial-scale=1,viewport-fit=cover");

  /* Bottom bar: the five places used every day. */
  const ICONS={home:'<path d="M4 11.5 12 4l8 7.5V20h-5.5v-5h-5v5H4z"/>',lessons:'<path d="M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V5c-3-.5-6 0-8 1.5zM12 6.5v13"/>',speak:'<path d="M4 5h16v11h-8.5L7 20v-4H4z"/>',
    review:'<path d="M8 4h12v12M4 8h12v12H4z"/>',space:'<path d="M5 20v-7M12 20V5M19 20v-10"/>'};
  const tabs=[["","home",FR?"Accueil":"Home"],["lessons/","lessons",FR?"Leçons":"Lessons"],["speak/","speak",FR?"Parler":"Speak"],["review/","review",FR?"Réviser":"Review"],["space/","space",FR?"Mon espace":"My space"]];
  const here=location.href.split(/[?#]/)[0].replace(/index\.html$/,""),bar=el("nav","app-tabs");bar.setAttribute("aria-label",FR?"Navigation de l’application":"App navigation");
  tabs.forEach(([path,icon,label])=>{const a=el("a");a.href=HOME+path;a.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+ICONS[icon]+"</svg>";
    a.append(el("span","",label));if(path?here.startsWith(HOME+path):here===HOME)a.setAttribute("aria-current","page");bar.append(a);});
  document.body.append(bar);

  /* Home page: "today" replaces the big welcome banner. */
  const box=document.querySelector("[data-app-today]");
  if(box){
    const lessons=json("jg-lessons-done-v1"),last=json("jg-last-lesson-v1").id,due=JGReview.due(JGReview.load()).length;
    const level=n=>n<=40?"a1":n<=90?"a2":n<=150?"b1":n<=220?"b2":"c1",known=/^(a1|a2|b1|b2|c1)-\d{3}$/.test(last||"");
    let n=known?Number(last.slice(3)):1;const again=known&&!lessons[last];
    const idOf=k=>level(k)+"-"+String(k).padStart(3,"0");
    while(n<290&&lessons[idOf(n)])n++;
    const main=box.querySelector("[data-app-lesson]"),words=box.querySelector("[data-app-words]"),name=level(n).toUpperCase()+" · "+String(n).padStart(3,"0");
    main.href=HOME+"lessons/"+idOf(n)+"/";
    main.querySelector("strong").textContent=(again?(FR?"Reprendre la leçon ":"Resume lesson "):known?(FR?"Leçon suivante : ":"Next lesson: "):(FR?"Commencer : leçon ":"Start: lesson "))+name;
    if(due)words.querySelector("strong").textContent=FR?due+(due>1?" mots à revoir":" mot à revoir"):due+(due>1?" words to review":" word to review");
    box.hidden=false;html.classList.add("has-today");
  }

  /* First launch: one question, two equal buttons, never asked again. */
  if(box&&!counting()){
    const q=el("section","app-question");q.setAttribute("aria-label",FR?"Question sur la mesure":"Question about counting");
    q.append(el("strong","",FR?"Veux-tu nous aider à compter ?":"Will you help us count?"),
      el("p","",FR?"Nous aimerions savoir combien de personnes installent l’application et y reviennent. Si tu dis oui, ton téléphone ajoute 1 à un total : à l’installation, puis si tu reviens après 1, 7 et 30 jours. Ni nom, ni identifiant.":"We would like to know how many people install the app and come back to it. If you say yes, your phone adds 1 to a total: when you install, then if you come back after 1, 7 and 30 days. No name, no identifier."));
    const row=el("div","app-question-row");[[FR?"Non merci":"No thanks",false],[FR?"Oui":"Yes",true]].forEach(([label,ok])=>{const b=el("button","button button-outline",label);b.type="button";b.addEventListener("click",()=>{choose(ok);q.remove();});row.append(b);});
    const more=el("a","text-link",FR?"En savoir plus":"Learn more");more.href=HOME+"account/#privacy";q.append(row,more);box.querySelector(".container").append(q);
  }
  count().catch(()=>{});

  /* iPhone: the sign-in link opens in Safari, which does not share its storage with the app. Say so instead of failing silently. */
  const form=document.querySelector("[data-account-form]");
  if(form&&ios){const p=el("p","account-warning",FR?"Sur iPhone et iPad, le lien reçu par e-mail s’ouvre dans Safari et ne connecte pas encore l’application. Ta progression reste enregistrée ici, dans l’application.":"On iPhone and iPad, the link sent by email opens in Safari and does not sign the app in yet. Your progress is still saved here, in the app.");form.before(p);}
})();

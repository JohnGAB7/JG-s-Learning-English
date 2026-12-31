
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

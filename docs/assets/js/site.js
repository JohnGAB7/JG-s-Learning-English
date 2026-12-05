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
      card.hidden=!(text.includes(q)&&(f==="all"||f===category));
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

/* ---- JG's Learning English: print, programme, review cards, news tabs ---- */
document.addEventListener("DOMContentLoaded",()=>{
  const search=document.querySelector("[data-search]");
  search?.addEventListener("input",()=>{if(search.value.trim())document.querySelectorAll(".soon-list").forEach(d=>d.open=true);});
  document.querySelectorAll("[data-print]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("details.answer").forEach(d=>d.open=true);window.print();}));

  const card=document.querySelector("[data-flashcard]");
  if(card&&window.REVIEW_CARDS){
    const all=window.REVIEW_CARDS,$=s=>document.querySelector(s);
    const lvl=$("[data-review-level]"),dir=$("[data-review-dir]");
    let w={};try{w=JSON.parse(localStorage.getItem("jg-review")||"{}");}catch(e){}
    const save=()=>{try{localStorage.setItem("jg-review",JSON.stringify(w));}catch(e){}};
    let cur=null,known=0,seen=0;
    const pick=()=>{const pool=all.filter(c=>lvl.value==="all"||c.lvl===lvl.value);let tot=0;const ws=pool.map(c=>{const x=w[c.en]??3;tot+=x;return x;});let r=Math.random()*tot;for(let i=0;i<pool.length;i++){r-=ws[i];if(r<=0)return pool[i];}return pool[pool.length-1];};
    const show=()=>{cur=pick();const en=dir.value==="en";$("[data-fc-meta]").textContent=`${cur.lvl} · lesson ${cur.n}`;$("[data-fc-front]").textContent=en?cur.en:cur.def;
      const back=$("[data-fc-back]");back.hidden=true;back.innerHTML="";const b=document.createElement("b");b.textContent=en?cur.def:cur.en;const p=document.createElement("p");p.lang="en";p.textContent=cur.ex;const a=document.createElement("a");a.href=cur.url;a.textContent=document.documentElement.lang==="fr"?"Retour à la leçon →":"Back to the lesson →";back.append(b,p,a);};
    const flip=()=>{const b=$("[data-fc-back]");b.hidden=!b.hidden;};
    const mark=ok=>{seen++;if(ok)known++;w[cur.en]=Math.max(1,Math.min(9,(w[cur.en]??3)+(ok?-1:2)));save();$("[data-fc-score]").textContent=document.documentElement.lang==="fr"?`Cette séance : ${known} sur ${seen} connus.`:`This session: ${known} known out of ${seen}.`;show();};
    card.addEventListener("click",flip);card.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();flip();}});
    $("[data-fc-flip]").addEventListener("click",flip);$("[data-fc-know]").addEventListener("click",()=>mark(true));$("[data-fc-again]").addEventListener("click",()=>mark(false));
    lvl.addEventListener("change",show);dir.addEventListener("change",show);show();
  }

  const tabs=[...document.querySelectorAll("[data-tab]")];
  if(tabs.length){
    const news=[...document.querySelectorAll("[data-pays]")],empty=document.querySelector("[data-news-empty]");
    const select=k=>{tabs.forEach(t=>t.setAttribute("aria-selected",String(t.dataset.tab===k)));let n=0;news.forEach(x=>{const ok=k==="all"||x.dataset.pays===k;x.hidden=!ok;if(ok)n++;});if(empty)empty.hidden=n>0;try{localStorage.setItem("jg-pays",k);}catch(e){}};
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

  document.querySelectorAll("[data-save-response]").forEach(button=>{
    const key=button.dataset.saveResponse;
    const field=document.getElementById("response-"+key);
    const feedback=document.querySelector('[data-save-feedback="'+key+'"]');
    try{if(field)field.value=localStorage.getItem("jg-speaking-"+key)||"";}catch(e){}
    button.addEventListener("click",()=>{
      try{localStorage.setItem("jg-speaking-"+key,field?.value||"");if(feedback)feedback.textContent="Saved on this device.";}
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
      if(feedback)feedback.textContent=done?"Progress saved on this device.":"";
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
    const studio=read("jg-studio-progress-v1"),review=read("jg-review"),keys=[];
    if(s)for(let i=0;i<s.length;i++)keys.push(s.key(i));
    set("lessons",Object.keys(read(LESSONS)).filter(k=>window.SPACE_LESSONS&&window.SPACE_LESSONS[k]).length);
    set("studios",Object.values(studio).filter(v=>v&&v.completed).length);
    set("speak",keys.filter(k=>k.startsWith("jg-speaking-complete-")&&s.getItem(k)==="1").length);
    set("review",Object.keys(review).length);
    set("review-hard",Object.values(review).filter(v=>Number(v)>=5).length);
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

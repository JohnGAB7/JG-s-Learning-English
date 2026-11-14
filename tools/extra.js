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
      const back=$("[data-fc-back]");back.hidden=true;back.innerHTML="";const b=document.createElement("b");b.textContent=en?cur.def:cur.en;const p=document.createElement("p");p.lang="en";p.textContent=cur.ex;const a=document.createElement("a");a.href=cur.url;a.textContent="Back to the lesson →";back.append(b,p,a);};
    const flip=()=>{const b=$("[data-fc-back]");b.hidden=!b.hidden;};
    const mark=ok=>{seen++;if(ok)known++;w[cur.en]=Math.max(1,Math.min(9,(w[cur.en]??3)+(ok?-1:2)));save();$("[data-fc-score]").textContent=`This session: ${known} known out of ${seen}.`;show();};
    card.addEventListener("click",flip);card.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();flip();}});
    $("[data-fc-flip]").addEventListener("click",flip);$("[data-fc-know]").addEventListener("click",()=>mark(true));$("[data-fc-again]").addEventListener("click",()=>mark(false));
    lvl.addEventListener("change",show);dir.addEventListener("change",show);show();
  }


  // Speaking lab: browser speech is a convenience voice, not recorded course audio.
  document.querySelectorAll("[data-speak-text]").forEach(button=>{
    button.addEventListener("click",()=>{
      if(!("speechSynthesis" in window)){button.textContent="Speech is not supported in this browser";return;}
      window.speechSynthesis.cancel();
      const utterance=new SpeechSynthesisUtterance(button.dataset.speakText);
      utterance.lang="en-GB";utterance.rate=.88;
      window.speechSynthesis.speak(utterance);
    });
  });
  const topicSearch=document.querySelector("[data-speaking-search]");
  const topicLevel=document.querySelector("[data-speaking-level]");
  const topicStatus=document.querySelector("[data-speaking-status]");
  const topicSkill=document.querySelector("[data-speaking-skill]");
  if(topicSearch&&topicLevel&&topicStatus&&topicSkill){
    const topics=[...document.querySelectorAll("[data-topic-card]")],empty=document.querySelector("[data-speaking-empty]");
    const apply=()=>{
      let visible=0;
      topics.forEach(card=>{
        const q=topicSearch.value.trim().toLowerCase();
        const level=topicLevel.value, status=topicStatus.value, skill=topicSkill.value;
        const matchText=!q||card.dataset.topicSearch.includes(q);
        const matchLevel=level==="all"||card.dataset.topicLevels.split(",").includes(level);
        const matchSkill=skill==="all"||card.dataset.topicSkills.split(",").includes(skill);
        const matchStatus=status==="all"||card.dataset.topicStatus===status;
        card.hidden=!(matchText&&matchLevel&&matchSkill&&matchStatus);
        if(!card.hidden)visible++;
      });
      document.querySelectorAll("[data-topic-card]").forEach(card=>{
        const section=card.closest("section[id^='universe-']");
        if(section){const any=[...section.querySelectorAll("[data-topic-card]")].some(x=>!x.hidden);section.hidden=!any;}
      });
      if(empty)empty.hidden=visible>0;
    };
    [topicSearch,topicLevel,topicStatus,topicSkill].forEach(x=>x.addEventListener(x===topicSearch?"input":"change",apply));
    apply();
  }
  document.querySelectorAll("[data-save-response]").forEach(button=>{
    const key=button.dataset.saveResponse,field=document.getElementById("response-"+key),feedback=document.querySelector('[data-save-feedback="'+key+'"]');
    const storageKey="jg-speaking-"+key;
    try{if(field)field.value=localStorage.getItem(storageKey)||"";}catch(e){}
    button.addEventListener("click",()=>{
      try{localStorage.setItem(storageKey,field?.value||"");if(feedback)feedback.textContent="Saved on this device.";}
      catch(e){if(feedback)feedback.textContent="Could not save in this browser.";}
    });
  });
  document.querySelectorAll("[data-writing-save]").forEach(button=>{
    const field=document.getElementById(button.dataset.writingSave);
    const key="jg-writing-"+button.dataset.writingSave;
    try{if(field)field.value=localStorage.getItem(key)||"";}catch(e){}
    button.addEventListener("click",()=>{
      const feedback=document.querySelector('[data-writing-feedback="'+button.dataset.writingSave+'"]');
      try{localStorage.setItem(key,field?.value||"");if(feedback)feedback.textContent="Saved on this device.";}
      catch(e){if(feedback)feedback.textContent="Could not save in this browser.";}
    });
  });
\n  const tabs=[...document.querySelectorAll("[data-tab]")];
  if(tabs.length){
    const news=[...document.querySelectorAll("[data-pays]")],empty=document.querySelector("[data-news-empty]");
    const select=k=>{tabs.forEach(t=>t.setAttribute("aria-selected",String(t.dataset.tab===k)));let n=0;news.forEach(x=>{const ok=k==="all"||x.dataset.pays===k;x.hidden=!ok;if(ok)n++;});if(empty)empty.hidden=n>0;try{localStorage.setItem("jg-pays",k);}catch(e){}};
    tabs.forEach(t=>t.addEventListener("click",()=>select(t.dataset.tab)));
    let s="all";try{s=localStorage.getItem("jg-pays")||"all";}catch(e){}
    select(tabs.some(t=>t.dataset.tab===s)?s:"all");
  }
});

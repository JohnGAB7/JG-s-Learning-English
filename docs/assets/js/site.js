document.addEventListener("DOMContentLoaded",()=>{const toggle=document.querySelector(".menu-toggle");const nav=document.querySelector(".nav-links");if(toggle&&nav)toggle.addEventListener("click",()=>{const open=nav.classList.toggle("is-open");toggle.setAttribute("aria-expanded",String(open));});const search=document.querySelector("[data-search]");const country=document.querySelector("[data-country]");const cards=[...document.querySelectorAll("[data-card]")];const apply=()=>{const q=(search?.value||"").trim().toLocaleLowerCase();const c=country?.value||"all";cards.forEach(card=>{const text=card.textContent.toLocaleLowerCase();const countries=(card.dataset.countries||"world").split(",");card.hidden=!(text.includes(q)&&(c==="all"||countries.includes("world")||countries.includes(c)));});};search?.addEventListener("input",apply);country?.addEventListener("change",apply);});
/* === Contenu généré (tools/build.py) === */
document.addEventListener("DOMContentLoaded",()=>{
  // Bibliothèque : masquer un niveau vide après filtrage
  const levels=[...document.querySelectorAll(".library-level")];
  if(levels.length){const upd=()=>setTimeout(()=>levels.forEach(l=>{l.hidden=![...l.querySelectorAll("[data-card]")].some(c=>!c.hidden);}),0);
    document.querySelector("[data-search]")?.addEventListener("input",upd);document.querySelector("[data-country]")?.addEventListener("change",upd);}
  // Mémo imprimable
  document.querySelectorAll("[data-print]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("details.answer").forEach(d=>d.open=true);window.print();}));
  // Cartes de révision : les mots ratés reviennent plus souvent
  const card=document.querySelector("[data-flashcard]");
  if(card&&window.REVIEW_CARDS){
    const all=window.REVIEW_CARDS,$=s=>document.querySelector(s);
    const lvl=$("[data-review-level]"),dir=$("[data-review-dir]");
    let w={};try{w=JSON.parse(localStorage.getItem("review-weights")||"{}");}catch(e){}
    const save=()=>{try{localStorage.setItem("review-weights",JSON.stringify(w));}catch(e){}};
    let cur=null,known=0,seen=0;
    const pick=()=>{const pool=all.filter(c=>lvl.value==="all"||c.lvl===lvl.value);let tot=0;const ws=pool.map(c=>{const x=w[c.en]??3;tot+=x;return x;});let r=Math.random()*tot;for(let i=0;i<pool.length;i++){r-=ws[i];if(r<=0)return pool[i];}return pool[pool.length-1];};
    const show=()=>{cur=pick();const en=dir.value==="en";$("[data-fc-meta]").textContent=`${cur.lvl} · NOTION ${cur.n}`;$("[data-fc-front]").textContent=en?cur.en:cur.fr;
      const back=$("[data-fc-back]");back.hidden=true;back.innerHTML="";const b=document.createElement("b");b.textContent=en?cur.fr:cur.en;const p=document.createElement("p");p.lang="en";p.textContent=cur.ex;const a=document.createElement("a");a.href=cur.url;a.textContent="Revoir la leçon →";back.append(b,p,a);};
    const flip=()=>{$("[data-fc-back]").hidden=!$("[data-fc-back]").hidden;};
    const mark=ok=>{seen++;if(ok)known++;w[cur.en]=Math.max(1,Math.min(9,(w[cur.en]??3)+(ok?-1:2)));save();$("[data-fc-score]").textContent=`Cette séance : ${known} su(s) sur ${seen}.`;show();};
    card.addEventListener("click",flip);card.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();flip();}});
    $("[data-fc-flip]").addEventListener("click",flip);$("[data-fc-know]").addEventListener("click",()=>mark(true));$("[data-fc-again]").addEventListener("click",()=>mark(false));
    lvl.addEventListener("change",show);dir.addEventListener("change",show);show();
  }
});

/* Favicon: resolve from the stylesheet so nested static pages use the right path. */
document.addEventListener("DOMContentLoaded",()=>{
  if(document.querySelector('link[rel="icon"]')) return;
  const sheet=document.querySelector('link[rel="stylesheet"]');
  if(!sheet) return;
  const icon=document.createElement("link");
  icon.rel="icon";
  icon.type="image/svg+xml";
  icon.href=new URL("../brand/favicon.svg",sheet.href).href;
  document.head.append(icon);
});

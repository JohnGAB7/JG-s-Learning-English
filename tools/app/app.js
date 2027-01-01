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

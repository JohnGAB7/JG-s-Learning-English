document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector(".nav-links");
  if (toggle && nav) toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(open));
  });

  // Parcours : recherche et filtre par niveau
  const search = document.querySelector("[data-search]");
  const filter = document.querySelector("[data-filter]");
  const levels = [...document.querySelectorAll("[data-level]")];
  const apply = () => {
    const q = (search?.value || "").trim().toLocaleLowerCase();
    const f = filter?.value || "all";
    levels.forEach(level => {
      const cards = [...level.querySelectorAll("[data-lesson]")];
      let shown = 0;
      cards.forEach(card => {
        const ok = card.textContent.toLocaleLowerCase().includes(q);
        card.hidden = !ok; if (ok) shown++;
      });
      level.hidden = (f !== "all" && level.dataset.level !== f) || (q && !shown);
    });
  };
  search?.addEventListener("input", apply);
  filter?.addEventListener("change", apply);

  // Mémo imprimable : ouvre la correction avant d'imprimer
  document.querySelectorAll("[data-print]").forEach(btn => btn.addEventListener("click", () => {
    document.querySelectorAll("details.answer").forEach(d => d.open = true);
    window.print();
  }));

  // Actualités : onglets par pays, choix retenu sur l'appareil
  const tabs = [...document.querySelectorAll("[data-tab]")];
  if (tabs.length) {
    const news = [...document.querySelectorAll("[data-pays]")];
    const empty = document.querySelector("[data-empty]");
    const select = key => {
      tabs.forEach(t => t.setAttribute("aria-selected", String(t.dataset.tab === key)));
      let shown = 0;
      news.forEach(n => { const ok = key === "tout" || n.dataset.pays === key; n.hidden = !ok; if (ok) shown++; });
      if (empty) empty.hidden = shown > 0;
      try { localStorage.setItem("pays", key); } catch (e) {}
    };
    tabs.forEach(t => t.addEventListener("click", () => select(t.dataset.tab)));
    let saved = "tout";
    try { saved = localStorage.getItem("pays") || "tout"; } catch (e) {}
    select(tabs.some(t => t.dataset.tab === saved) ? saved : "tout");
  }
});

/* Optional learner account (Supabase, magic link) — copied to docs/assets/js/account.js by tools/build.py.
 *
 * Local-first: the site works without an account and keeps saving progress in the browser.
 * When the learner signs in, completed Studio activities and Speak units are merged with the account
 * (union of completions; "completed" never goes back to "started", the database enforces it too).
 * Lessons marked as finished (lesson:<id>) are synced too. Only the public project URL and the publishable key are here; RLS limits every row to its owner.
 * supabase-js is loaded only on the account page, or on other pages when a session already exists.
 */
(function () {
  "use strict";
  var SUPABASE_URL = "https://fowrmohjqkufxujvucdy.supabase.co";
  var SUPABASE_KEY = "sb_publishable_ySV0X4QP1PeW4bG1J5I87w_E-7Jzx1p";
  /* Exact version + Subresource Integrity: the browser refuses the file if the CDN ever serves different bytes.
   To update: take the new version's dist/umd/supabase.js from the npm tarball and recompute sha384. */
  var LIB = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.119.0/dist/umd/supabase.js";
  var LIB_SRI = "sha384-uteMfOloLDGt042uDz+xHGF3ym63/WQ6rFq7murQRG8Ih7QrXGEGNtWd8688sb4O";
  var SESSION_KEY = "sb-fowrmohjqkufxujvucdy-auth-token";
  var STUDIO_KEY = "jg-studio-progress-v1";
  var SPEAK_PREFIX = "jg-speaking-complete-";
  var LESSONS_KEY = "jg-lessons-done-v1";
  var ITEM_ID = /^(lesson|studio|speak|review):[a-z0-9][a-z0-9._:-]*$/;
  var FR = document.documentElement.lang === "fr";
  var tr = function (en, fr) { return FR ? fr : en; };

  function store() { try { return window.localStorage; } catch (e) { return null; } }
  function readJSON(key) {
    var s = store(); if (!s) return {};
    try { var v = JSON.parse(s.getItem(key) || "{}"); return v && typeof v === "object" && !Array.isArray(v) ? v : {}; } catch (e) { return {}; }
  }

  /* Local completions as progress records {item_id, status, updated_at}. */
  function localRecords() {
    var out = [], s = store(); if (!s) return out;
    var studio = readJSON(STUDIO_KEY);
    Object.keys(studio).forEach(function (id) {
      if (studio[id] && studio[id].completed) out.push({ item_id: "studio:" + id, status: "completed", updated_at: studio[id].completedAt || new Date(0).toISOString() });
    });
    var lessons = readJSON(LESSONS_KEY);
    Object.keys(lessons).forEach(function (id) {
      out.push({ item_id: "lesson:" + id, status: "completed", updated_at: lessons[id] || new Date(0).toISOString() });
    });
    for (var i = 0; i < s.length; i++) {
      var k = s.key(i);
      if (k && k.indexOf(SPEAK_PREFIX) === 0 && s.getItem(k) === "1") out.push({ item_id: "speak:" + k.slice(SPEAK_PREFIX.length), status: "completed", updated_at: new Date(0).toISOString() });
    }
    return out.filter(function (r) { return ITEM_ID.test(r.item_id) && r.item_id.length <= 180; });
  }

  /* Write account completions back into the browser; never removes anything local. */
  function applyRemote(rows) {
    var s = store(); if (!s) return 0;
    var studio = readJSON(STUDIO_KEY), lessons = readJSON(LESSONS_KEY), added = 0, studioChanged = false, lessonsChanged = false;
    rows.forEach(function (r) {
      if (r.status !== "completed") return;
      var m = /^(studio|speak|lesson):(.+)$/.exec(r.item_id); if (!m) return;
      if (m[1] === "lesson" && !lessons[m[2]]) { lessons[m[2]] = r.updated_at; lessonsChanged = true; added++; }
      if (m[1] === "studio" && !(studio[m[2]] && studio[m[2]].completed)) { studio[m[2]] = { completed: true, completedAt: r.updated_at }; studioChanged = true; added++; }
      if (m[1] === "speak" && s.getItem(SPEAK_PREFIX + m[2]) === null) { try { s.setItem(SPEAK_PREFIX + m[2], "1"); added++; } catch (e) {} }
    });
    if (studioChanged) { try { s.setItem(STUDIO_KEY, JSON.stringify(studio)); } catch (e) {} }
    if (lessonsChanged) { try { s.setItem(LESSONS_KEY, JSON.stringify(lessons)); } catch (e) {} }
    return added;
  }

  function loadLib() {
    return new Promise(function (ok, ko) {
      if (window.supabase && window.supabase.createClient) return ok(window.supabase);
      var sc = document.createElement("script"); sc.src = LIB; sc.integrity = LIB_SRI; sc.crossOrigin = "anonymous"; sc.async = true;
      sc.onload = function () { ok(window.supabase); }; sc.onerror = function () { ko(new Error("lib")); };
      document.head.appendChild(sc);
    });
  }
  var clientPromise = null;
  function client() {
    if (!clientPromise) clientPromise = loadLib().then(function (lib) {
      return lib.createClient(SUPABASE_URL, SUPABASE_KEY, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: "implicit" } });
    });
    return clientPromise;
  }

  /* Push local completions, then pull the account's completions. Returns {pushed, pulled, total}. */
  function sync(sb, user) {
    var local = localRecords();
    var push = local.map(function (r) { return { user_id: user.id, item_id: r.item_id, status: r.status, updated_at: r.updated_at }; });
    var up = push.length ? sb.from("progress").upsert(push, { onConflict: "user_id,item_id" }) : Promise.resolve({ error: null });
    return up.then(function (res) {
      if (res.error) throw res.error;
      return sb.from("progress").select("item_id,status,updated_at").eq("user_id", user.id).limit(5000);
    }).then(function (res) {
      if (res.error) throw res.error;
      var pulled = applyRemote(res.data || []);
      try { store().setItem("jg-account-last-sync", new Date().toISOString()); } catch (e) {}
      try { document.dispatchEvent(new CustomEvent("account:synced")); } catch (e) {}
      return { pushed: push.length, pulled: pulled, total: (res.data || []).length };
    });
  }

  /* ---------- account page ---------- */
  var root = document.querySelector("[data-account]");
  if (root) {
    var $ = function (sel) { return root.querySelector(sel); };
    var status = $("[data-account-status]"), form = $("[data-account-form]"), signed = $("[data-account-signed]"), codeForm = $("[data-account-code]"), sentTo = "";
    var say = function (txt, state) { status.textContent = txt; status.dataset.state = state || ""; };
    var show = function (user) {
      form.hidden = !!user; signed.hidden = !user; if (user) codeForm.hidden = true; var warn = $("[data-account-warning]"); if (warn) warn.hidden = !!user;
      if (user) $("[data-account-email]").textContent = user.email || "";
    };
    say(tr("Checking your account…", "Vérification de ton compte…"));
    client().then(function (sb) {
      var running = false;
      var doSync = function (user) {
        if (running) return; running = true;
        say(tr("Syncing your progress…", "Synchronisation de ta progression…"));
        sync(sb, user).then(function (r) {
          say(tr("Progress saved to your account: " + r.total + " completed item(s). " + r.pulled + " new on this device.",
                 "Progression enregistrée sur ton compte : " + r.total + " élément(s) terminé(s). " + r.pulled + " nouveau(x) sur cet appareil."), "ok");
        }).catch(function () {
          say(tr("Sync failed. Your progress is still saved in this browser; try again later.",
                 "La synchronisation a échoué. Ta progression reste enregistrée dans ce navigateur ; réessaie plus tard."), "error");
        }).then(function () { running = false; });
      };
      sb.auth.getSession().then(function (r) {
        var user = r.data && r.data.session && r.data.session.user;
        show(user);
        if (user) doSync(user); else say(tr("You are not signed in. Your progress is saved in this browser only.", "Tu n'es pas connecté·e. Ta progression est enregistrée dans ce navigateur seulement."));
      });
      sb.auth.onAuthStateChange(function (event, session) {
        if (event === "SIGNED_IN" && session) { show(session.user); doSync(session.user); }
        if (event === "SIGNED_OUT" && !signed.hidden) { show(null); say(tr("Signed out. Your progress stays in this browser.", "Déconnecté·e. Ta progression reste dans ce navigateur.")); }
      });
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var email = (form.querySelector("input[type=email]").value || "").trim();
        if (!email) return;
        var btn = form.querySelector("button"); btn.disabled = true;
        sb.auth.signInWithOtp({ email: email, options: { emailRedirectTo: window.JGApp ? window.JGApp.site + (FR ? "" : "en/") + "account/" : location.origin + location.pathname, shouldCreateUser: true } }).then(function (r) {
          btn.disabled = false;
          if (r.error) say(tr("We couldn't send the link. Check the address, or try again in a few minutes.", "Impossible d'envoyer le lien. Vérifie l'adresse ou réessaie dans quelques minutes."), "error");
          else { sentTo = email; codeForm.hidden = false; codeForm.querySelector("input").focus();
            say(tr("Check your inbox: type the code from our email below.", "Regarde ta boîte mail : tape ci-dessous le code reçu par e-mail."), "ok"); }
        });
      });
      /* The code works everywhere, also in an installed app, where the link of the email would open the browser instead. */
      codeForm.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var code = (codeForm.querySelector("input").value || "").replace(/\D/g, ""), btn = codeForm.querySelector("button");
        if (!code || !sentTo) return;
        btn.disabled = true;
        sb.auth.verifyOtp({ email: sentTo, token: code, type: "email" }).then(function (r) {
          btn.disabled = false;
          if (r.error) say(tr("This code is wrong or too old. Check it, or ask for a new one.", "Ce code est faux ou trop ancien. Vérifie-le ou demandes-en un nouveau."), "error");
          else { codeForm.hidden = true; codeForm.reset(); }
        });
      });
      var del = $("[data-account-delete]"), sure = $("[data-account-delete-sure]");
      del.addEventListener("click", function () { sure.hidden = false; del.hidden = true; });
      $("[data-account-delete-no]").addEventListener("click", function () { sure.hidden = true; del.hidden = false; });
      $("[data-account-delete-yes]").addEventListener("click", function (ev) {
        var btn = ev.currentTarget; btn.disabled = true;
        sb.rpc("delete_my_account").then(function (r) {
          btn.disabled = false;
          if (r.error) { say(tr("The account could not be deleted. Try again, or write to us.", "Le compte n'a pas pu être supprimé. Réessaie ou écris-nous."), "error"); return; }
          sb.auth.signOut({ scope: "local" }).then(function () { sure.hidden = true; del.hidden = false; show(null);
            say(tr("Your account and its progress have been deleted. What is saved on this device stays here.", "Ton compte et sa progression sont supprimés. Ce qui est enregistré sur cet appareil y reste."), "ok"); });
        });
      });
      $("[data-account-sync]").addEventListener("click", function () { sb.auth.getUser().then(function (r) { if (r.data && r.data.user) doSync(r.data.user); }); });
      $("[data-account-signout]").addEventListener("click", function () { sb.auth.signOut(); });
    }).catch(function () {
      form.hidden = true; signed.hidden = true;
      say(tr("Accounts are unavailable right now. Your progress is still saved in this browser.", "Les comptes sont indisponibles pour le moment. Ta progression reste enregistrée dans ce navigateur."), "error");
    });
    return;
  }

  /* ---------- other pages: quiet background sync, only if already signed in ---------- */
  var s = store();
  if (!s || !s.getItem(SESSION_KEY)) return;
  var send = function () {
    client().then(function (sb) {
      return sb.auth.getSession().then(function (r) { var u = r.data && r.data.session && r.data.session.user; if (u) return sync(sb, u); });
    }).catch(function () {});
  };
  document.addEventListener("studio:complete", function () { setTimeout(send, 300); });
  document.addEventListener("lesson:complete", function () { setTimeout(send, 300); });
  document.addEventListener("click", function (ev) { if (ev.target.closest && ev.target.closest("[data-complete-unit]")) setTimeout(send, 300); });
  send();
})();

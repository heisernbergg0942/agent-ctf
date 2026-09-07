/* CTF-Dashboard SPA — vanilla JS, no framework */
"use strict";

const $ = (sel, el = document) => el.querySelector(sel);
const view = $("#view");
let CHALLENGES = [];
let COMPS = [];
let currentChallenge = null;
let activeTerm = null;
let termPoll = null;
let runSource = null;

async function api(url, opts) {
  const r = await fetch(url, opts);
  if (!r.ok) {
    let msg = r.statusText;
    try { msg = (await r.json()).error || msg; } catch {}
    throw new Error(msg);
  }
  return r.json();
}

const esc = s => s.replace(/[&<>"']/g, c =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const STATUS_META = {
  "solved":        { label: "Solved",       icon: "✅" },
  "in-progress":   { label: "In progress",  icon: "🟡" },
  "not-solved":    { label: "Not solved",   icon: "⬜" },
  "decoy":         { label: "Decoy",        icon: "🚩" },
};
const pill = st => {
  const m = STATUS_META[st] || STATUS_META["not-solved"];
  return `<span class="pill ${esc(st)}"><span class="dot ${esc(st)}"></span>${m.icon} ${m.label}</span>`;
};

// ------------------------------------------------------------ toasts

function toast(msg, kind = "success") {
  const t = document.createElement("div");
  t.className = "toast" + (kind === "success" ? "" : " " + kind);
  t.textContent = msg;
  $("#toasts").appendChild(t);
  setTimeout(() => { t.style.opacity = "0"; t.style.transition = "opacity .3s"; }, 2600);
  setTimeout(() => t.remove(), 3000);
}

// ------------------------------------------------------------ modal

function openModal(html) {
  const ov = $("#modal-overlay"), m = $("#modal");
  m.innerHTML = html;
  ov.classList.remove("hidden");
  const close = () => { ov.classList.add("hidden"); m.innerHTML = ""; };
  ov.onclick = e => { if (e.target === ov) close(); };
  document.onkeydown = e => { if (e.key === "Escape") close(); };
  m.querySelectorAll("[data-close]").forEach(b => b.onclick = close);
  return close;
}

// ------------------------------------------------------------ router

function route() {
  const hash = location.hash.slice(1) || "/";
  document.querySelectorAll("#mainnav a").forEach(a =>
    a.classList.toggle("active", hash.startsWith(a.getAttribute("href").slice(1))));
  stopTermPolling();
  if (hash.startsWith("/challenge/")) showChallenge(decodeURIComponent(hash.slice(11)));
  else if (hash === "/challenges") showChallengeList();
  else if (hash === "/verify") showVerify();
  else showDashboard();
}
window.addEventListener("hashchange", route);

// ------------------------------------------------------------ data

async function loadChallenges() {
  [CHALLENGES, COMPS] = await Promise.all([api("/api/challenges"), api("/api/competitions")]);
  const comps = [...new Set(CHALLENGES.map(c => c.competition))].sort();
  const cats = [...new Set(CHALLENGES.map(c => c.category))].sort();
  const fc = $("#f-comp"), fcat = $("#f-cat");
  for (const c of comps) if (!fc.querySelector(`option[value="${CSS.escape(c)}"]`))
    fc.add(new Option(c, c));
  for (const c of cats) if (!fcat.querySelector(`option[value="${CSS.escape(c)}"]`))
    fcat.add(new Option(c, c));
  renderTree(CHALLENGES);
}

// ------------------------------------------------------------ dashboard

async function showDashboard() {
  view.innerHTML = "<h1>Dashboard</h1><p class='muted'>Loading…</p>";
  const o = await api("/api/overview");
  const s = o.stats;
  const untouched = s.total - s.solved - s["in-progress"];
  view.innerHTML = `
    <h1>Welcome back, hacker 👋</h1>
    <p class="sub">Here's the state of your CTF workspace.</p>
    <div class="cards">
      <div class="card c-total" data-goto="/challenges"><div class="num">${s.total}</div><div class="lbl">🎯 Challenges</div></div>
      <div class="card c-solved" data-goto="/challenges" data-status="solved"><div class="num">${s.solved}</div><div class="lbl">✅ Solved</div></div>
      <div class="card c-progress" data-goto="/challenges" data-status="in-progress"><div class="num">${s["in-progress"]}</div><div class="lbl">🟡 In progress</div></div>
      <div class="card" data-goto="/challenges" data-status="not-solved"><div class="num">${untouched}</div><div class="lbl">⬜ Untouched</div></div>
      <div class="card c-flags"><div class="num">${s.flags}</div><div class="lbl">🏴 Flags captured</div></div>
    </div>

    <div class="quick">
      <button class="btn big primary" id="qa-new-comp">🏆 New competition</button>
      <button class="btn big" id="qa-new-chall">🧩 New challenge</button>
      <a class="btn big" href="#/verify" style="text-decoration:none;display:inline-flex;align-items:center">✅ Run baseline verify</a>
    </div>

    <h2>Progress by competition</h2>
    ${Object.keys(o.per_competition).length ? `<table>${Object.entries(o.per_competition).map(([name, c]) => {
      const pct = c.total ? Math.round(100 * c.solved / c.total) : 0;
      return `<tr><td style="width:200px"><a href="#/challenges" data-comp="${esc(name)}">${esc(name)}</a></td>
        <td><span class="progress"><div style="width:${pct}%"></div></span></td>
        <td class="mono">${c.solved}/${c.total}</td>
        <td class="muted">${pct}%</td></tr>`;
    }).join("")}</table>`
    : `<div class="empty"><span class="big-emoji">🌱</span><h3>No competitions yet</h3><p>Create your first competition to get started.</p></div>`}

    <h2>Recently updated</h2>
    ${o.recent.length ? `<table><tr><th>Challenge</th><th>Status</th><th>Updated</th></tr>
      ${o.recent.map(r => `<tr><td><a href="#/challenge/${encodeURIComponent(r.path)}">${esc(r.path)}</a></td>
        <td>${pill(r.status)}</td><td class="muted mono">${esc(r.updated || "")}</td></tr>`).join("")}
      </table>`
    : `<div class="empty"><span class="big-emoji">📝</span><h3>No activity yet</h3><p>Open a challenge and set its status — it will show up here.</p></div>`}`;

  view.querySelectorAll(".card[data-goto]").forEach(c => c.addEventListener("click", () => {
    if (c.dataset.status) $("#f-status").value = c.dataset.status; else $("#f-status").value = "";
    applyFilters();
    location.hash = c.dataset.goto;
  }));
  view.querySelectorAll("[data-comp]").forEach(a => a.addEventListener("click", () => {
    $("#f-comp").value = a.dataset.comp;
    applyFilters();
  }));
  $("#qa-new-comp").addEventListener("click", modalNewCompetition);
  $("#qa-new-chall").addEventListener("click", () => modalNewChallenge());
}

// ------------------------------------------------------------ new competition modal

function modalNewCompetition() {
  const close = openModal(`
    <h2>🏆 New competition</h2>
    <p class="sub">Creates a folder for the competition plus one subfolder per category. It appears in the sidebar immediately.</p>
    <label for="m-nc-name">Competition name</label>
    <input type="text" id="m-nc-name" placeholder="e.g. ArabSecurityCTF">
    <div class="hint">Letters, numbers, spaces, <code>_ - .</code> — no slashes.</div>
    <label for="m-nc-cats">Categories</label>
    <input type="text" id="m-nc-cats" placeholder="Web, Crypto, PWN, Forensics, Reverse">
    <div class="hint">Comma-separated. You can add more folders later on disk — rescan picks them up.</div>
    <div class="modal-actions">
      <button class="btn" data-close>Cancel</button>
      <button class="btn primary" id="m-nc-go">Create competition</button>
    </div>`);
  $("#m-nc-name").focus();
  const go = async () => {
    const name = $("#m-nc-name").value.trim();
    const categories = $("#m-nc-cats").value.split(",").map(s => s.trim()).filter(Boolean);
    if (!name) { toast("Enter a competition name", "error"); return; }
    try {
      const r = await api("/api/competitions", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, categories }) });
      close();
      toast(`Competition "${r.created}" created 🎉`);
      await loadChallenges();
      showDashboard();
    } catch (e) { toast(e.message, "error"); }
  };
  $("#m-nc-go").onclick = go;
  $("#modal").querySelectorAll("input").forEach(i => i.onkeydown = e => { if (e.key === "Enter") go(); });
}

// ------------------------------------------------------------ new challenge modal

function modalNewChallenge(presetComp = "", presetCat = "") {
  const close = openModal(`
    <h2>🧩 New challenge</h2>
    <p class="sub">Creates the challenge folder with a starter <code>solve.py</code> and <code>writeup.md</code>, then opens it.</p>
    <label for="m-nch-comp">Competition</label>
    <select id="m-nch-comp">${COMPS.map(c =>
      `<option ${c.name === presetComp ? "selected" : ""}>${esc(c.name)}</option>`).join("")}</select>
    <label for="m-nch-cat">Category</label>
    <input type="text" id="m-nch-cat" list="m-nch-cats" placeholder="e.g. Web (leave blank for competition root)" value="${esc(presetCat)}">
    <datalist id="m-nch-cats"></datalist>
    <label for="m-nch-name">Challenge name</label>
    <input type="text" id="m-nch-name" placeholder="baby-xss  —  or nested: Chall/baby-xss">
    <div class="hint">Nesting is supported: <code>Chall/baby-xss</code> → <code>Comp/Web/Chall/baby-xss</code></div>
    <label style="display:flex;align-items:center;gap:8px;font-weight:500;margin-top:16px">
      <input type="checkbox" id="m-nch-tpl" checked style="width:auto"> Create starter solve.py + writeup.md
    </label>
    <div class="modal-actions">
      <button class="btn" data-close>Cancel</button>
      <button class="btn primary" id="m-nch-go">Create challenge</button>
    </div>`);
  const fillCats = () => {
    const c = COMPS.find(x => x.name === $("#m-nch-comp").value);
    $("#m-nch-cats").innerHTML = (c?.categories || []).map(x => `<option>${esc(x)}</option>`).join("");
  };
  $("#m-nch-comp").onchange = fillCats;
  fillCats();
  $("#m-nch-name").focus();
  const go = async () => {
    const body = {
      competition: $("#m-nch-comp").value,
      category: $("#m-nch-cat").value.trim(),
      name: $("#m-nch-name").value.trim(),
      template: $("#m-nch-tpl").checked,
    };
    if (!body.name) { toast("Enter a challenge name", "error"); return; }
    try {
      const r = await api("/api/challenges", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body) });
      close();
      toast(`Challenge created 🚀`);
      await loadChallenges();
      location.hash = "#/challenge/" + encodeURIComponent(r.path);
    } catch (e) { toast(e.message, "error"); }
  };
  $("#m-nch-go").onclick = go;
  $("#modal").querySelectorAll("input").forEach(i => i.onkeydown = e => { if (e.key === "Enter") go(); });
}

// ------------------------------------------------------------ checksec

async function runChecksec(chPath, fname) {
  const out = $("#cs-out");
  out.innerHTML = `<p class="muted">🛡️ analyzing ${esc(fname)}…</p>`;
  try {
    const r = await api("/api/checksec", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: chPath + "/" + fname }) });
    const row = (label, good, val) => `<tr>
      <td>${esc(label)}</td><td>${good ? "✅" : "⚠️"}</td>
      <td class="mono">${esc(String(val))}</td></tr>`;
    out.innerHTML = `<h2 style="margin-top:14px">🛡️ ${esc(fname)}</h2>
      <table style="max-width:560px">
      ${row("Architecture", true, `${r.arch} / ${r.bits}-bit / ${r.endian}`)}
      ${row("PIE (ASLR)", !r.pie, r.pie ? "enabled" : "not enabled")}
      ${row("NX stack", r.nx, r.nx ? "NX enabled" : "executable stack")}
      ${row("Stack canary", r.canary, r.canary ? "present" : "absent")}
      ${row("RELRO", r.relro === "Full", r.relro + " RELRO")}
      ${row("FORTIFY", r.fortify, r.fortify ? "fortified" : "not fortified")}
      ${row("RPATH", !r.rpath, r.rpath ? "set (hijack risk)" : "clean")}
      ${row("RUNPATH", !r.runpath, r.runpath ? "set (hijack risk)" : "clean")}
      </table>`;
  } catch (e) {
    out.innerHTML = `<p class="muted">🛡️ ${esc(fname)}: ${esc(e.message)}</p>`;
    toast(e.message, "error");
  }
}

// ------------------------------------------------------------ content search

async function runContentSearch(q) {
  const box = $("#cs-search-out");
  if (!q || q.length < 2) { box.innerHTML = ""; return; }
  box.innerHTML = "<p class='muted'>Searching file contents…</p>";
  try {
    const r = await api("/api/search?q=" + encodeURIComponent(q));
    box.innerHTML = r.length ? `
      <h2 style="margin-top:20px">🔎 “${esc(q)}” — ${r.length} file${r.length > 1 ? "s" : ""}</h2>
      <table><tr><th>File</th><th>Line</th><th>Match</th></tr>
      ${r.map(m => `<tr><td class="mono"><a href="#/challenge/${encodeURIComponent(String(m.path).split("/").slice(0, -1).join("/"))}">${esc(m.path)}</a></td>
        <td class="muted mono">${m.line}</td>
        <td class="mono" style="word-break:break-all">${esc(m.text)}</td></tr>`).join("")}
      </table>`
    : `<div class="empty" style="margin-top:20px"><span class="big-emoji">🕳️</span>
       <h3>Nothing found</h3><p>No file contains “${esc(q)}”.</p></div>`;
  } catch (e) { box.innerHTML = `<p class="muted">${esc(e.message)}</p>`; }
}

// ------------------------------------------------------------ challenge list

function filtered() {
  const q = $("#search").value.toLowerCase();
  const comp = $("#f-comp").value, cat = $("#f-cat").value, st = $("#f-status").value;
  if (st === "starred") return CHALLENGES.filter(c => c.star &&
    (!comp || c.competition === comp) && (!cat || c.category === cat) &&
    (!q || c.name.toLowerCase().includes(q) || c.path.toLowerCase().includes(q)));
  return CHALLENGES.filter(c =>
    (!comp || c.competition === comp) &&
    (!cat || c.category === cat) &&
    (!st || c.status === st) &&
    (!q || c.name.toLowerCase().includes(q) || c.path.toLowerCase().includes(q)));
}

function renderTree(list) {
  const tree = $("#tree");
  const groups = {};
  for (const c of list) {
    (groups[c.competition] ??= {});
    (groups[c.competition][c.category] ??= []).push(c);
  }
  tree.innerHTML = Object.entries(groups).map(([comp, cats]) => `
    <div class="comp">
      <div class="comp-name">${esc(comp)}</div>
      ${Object.entries(cats).map(([cat, chs]) => `
        <div class="cat"><div class="cat-name">${esc(cat)} · ${chs.length}</div>
        ${chs.map(c => `<a class="ch-item" href="#/challenge/${encodeURIComponent(c.path)}">
          <span class="dot ${esc(c.status)}"></span>${c.star ? "⭐ " : ""}${esc(c.name)}</a>`).join("")}`).join("")}</div>
    </div>`).join("");
}

function applyFilters() { renderTree(filtered()); }

function showChallengeList() {
  const list = filtered();
  view.innerHTML = `
    <div class="ch-head">
      <div class="titles">
        <h1>🎯 Challenges <span class="badge">${list.length}</span></h1>
        <p class="sub">${list.length ? "Click a challenge to open it." : ""}</p>
      </div>
      <div style="display:flex;gap:10px;align-items:flex-start">
        <a class="btn" href="/api/export.csv" style="text-decoration:none">⬇️ Export CSV</a>
        <button class="btn primary" id="lst-new">🧩 New challenge</button>
      </div>
    </div>
    <div class="toolbar">
      <input type="text" id="cs-q" placeholder="🔎 search inside all files (min 2 chars)…" size="42">
      <button class="btn" id="cs-go">Search</button>
    </div>
    <div id="cs-search-out"></div>
    ${list.length ? `<table class="filelist"><tr><th>Name</th><th>Competition</th><th>Category</th>
      <th>Status</th><th>Flag</th></tr>
    ${list.map(c => `<tr>
      <td>${c.star ? "⭐ " : ""}<a href="#/challenge/${encodeURIComponent(c.path)}">${esc(c.name)}</a>
        ${c.solvers.length ? `<span class="badge">⚙️ ${c.solvers.length} solver${c.solvers.length > 1 ? "s" : ""}</span>` : ""}
        ${c.has_writeup ? `<span class="badge">📝 writeup</span>` : ""}
        ${c.target ? `<span class="badge">🎯 ${esc(c.target)}</span>` : ""}</td>
      <td>${esc(c.competition)}</td><td>${esc(c.category)}</td>
      <td>${pill(c.status)}</td>
      <td>${c.flag ? `<code>${esc(c.flag)}</code>` : `<span class="muted">—</span>`}</td>
    </tr>`).join("")}</table>`
    : `<div class="empty"><span class="big-emoji">🔍</span><h3>No challenges match</h3>
       <p>Try clearing the filters, or create a new challenge.</p>
       <p style="margin-top:14px"><button class="btn primary" id="lst-new2">🧩 New challenge</button></p></div>`}`;
  $("#lst-new").onclick = () => modalNewChallenge($("#f-comp").value, $("#f-cat").value);
  const b2 = $("#lst-new2");
  if (b2) b2.onclick = () => modalNewChallenge();
  $("#cs-go").onclick = () => runContentSearch($("#cs-q").value.trim());
  $("#cs-q").onkeydown = e => { if (e.key === "Enter") runContentSearch($("#cs-q").value.trim()); };
}

["search", "f-comp", "f-cat", "f-status"].forEach(id =>
  $("#" + id).addEventListener("input", () => {
    applyFilters();
    if ((location.hash.slice(1) || "/") === "/challenges") showChallengeList();
  }));

// ------------------------------------------------------------ challenge detail

async function showChallenge(path) {
  view.innerHTML = "<h1>…</h1><p class='muted'>Loading…</p>";
  let ch;
  try { ch = await api("/api/challenge/" + encodeURIComponent(path)); }
  catch (e) {
    view.innerHTML = `<div class="empty"><span class="big-emoji">😢</span>
      <h3>Challenge not found</h3><p>${esc(e.message)}</p>
      <p style="margin-top:14px"><a class="btn" href="#/challenges">← Back to challenges</a></p></div>`;
    return;
  }
  currentChallenge = path;
  const t = ch.tracker || {};
  const status = t.status || "not-solved";
  const leaf = path.split("/").pop();

  view.innerHTML = `
    <div class="ch-head">
      <div class="titles">
        <h1>${esc(leaf)}</h1>
        <p class="sub mono">${esc(path)}</p>
      </div>
    </div>
    <div class="status-bar">
      <button class="btn sm" id="c-star" title="Star this challenge">${t.star ? "⭐ Starred" : "☆ Star"}</button>
      ${pill(status)}
      <select id="c-status" title="Status">
        ${Object.entries(STATUS_META).map(([v, m]) =>
          `<option value="${v}" ${v === status ? "selected" : ""}>${m.icon} ${m.label}</option>`).join("")}
      </select>
      <input type="text" id="c-flag" placeholder="paste flag here…" value="${esc(t.flag || "")}">
      <input type="text" id="c-target" placeholder="🎯 target, e.g. nc host 1337 or http://…" value="${esc(t.target || "")}" style="min-width:200px">
      <button class="btn primary" id="c-save">💾 Save</button>
      <button class="btn danger sm" id="c-del" title="Move to trash">🗑️</button>
    </div>
    <div class="tabs">
      <button data-tab="files" class="active">📁 Files</button>
      <button data-tab="run">▶️ Run</button>
      <button data-tab="writeup">📝 Writeup</button>
      <button data-tab="terminal">🖥️ Terminal</button>
      <button data-tab="notes">📌 Notes</button>
    </div>
    <div id="tab-body"></div>`;

  view.querySelectorAll(".tabs button").forEach(b =>
    b.addEventListener("click", () => {
      view.querySelectorAll(".tabs button").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      renderTab(b.dataset.tab, ch);
    }));

  const save = async () => {
    await api("/api/tracker", {
      method: "PUT", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path, status: $("#c-status").value,
                             flag: $("#c-flag").value.trim(),
                             target: $("#c-target").value.trim() }) });
    toast("Saved 💾");
    loadChallenges();
  };
  $("#c-save").addEventListener("click", save);
  $("#c-flag").addEventListener("keydown", e => { if (e.key === "Enter") save(); });
  $("#c-status").addEventListener("change", save);

  const starBtn = $("#c-star");
  const toggleStar = async () => {
    const now = !t.star;
    await api("/api/tracker", {
      method: "PUT", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path, star: now }) });
    t.star = now;
    starBtn.textContent = now ? "⭐ Starred" : "☆ Star";
    toast(now ? "Added to starred ⭐" : "Unstarred");
    loadChallenges();
  };
  starBtn.addEventListener("click", toggleStar);

  $("#c-del").addEventListener("click", () => {
    const close = openModal(`
      <h2>🗑️ Delete challenge?</h2>
      <p class="sub">This moves <code>${esc(path)}</code> to <code>.ctf-trash/</code>.
      It disappears from the dashboard but stays recoverable on disk.</p>
      <div class="modal-actions">
        <button class="btn" data-close>Cancel</button>
        <button class="btn danger" id="m-del-go">Yes, delete it</button>
      </div>`);
    $("#m-del-go").onclick = async () => {
      try {
        await api("/api/challenge/" + encodeURIComponent(path) + "/delete",
                  { method: "POST" });
        close();
        toast("Challenge moved to .ctf-trash 🗑️");
        await loadChallenges();
        location.hash = "#/challenges";
      } catch (e) { toast(e.message, "error"); }
    };
  });

  renderTab("files", ch);
}

function renderTab(tab, ch) {
  const body = $("#tab-body");
  stopTermPolling();
  if (tab === "files") {
    body.innerHTML = `
      <div class="toolbar">
        <input type="file" id="up-file" style="font-size:13px">
        <button class="btn" id="up-go">📤 Upload</button>
        <span id="up-msg" class="muted"></span>
      </div>
      <div id="cs-out"></div>
      ${ch.files.length ? `
      <table class="filelist"><tr><th>File</th><th>Size</th><th></th></tr>
      ${ch.files.map(f => `<tr><td>${esc(f.name)} ${f.elf ? '<span class="badge">🛡️ ELF</span>' : ""}</td>
        <td class="muted mono">${f.size} B</td>
        <td>${f.elf ? `<button class="btn sm" data-cs="${esc(f.name)}">🛡️ checksec</button>` : ""}
            <button class="btn sm" data-edit="${esc(f.name)}">✏️ edit</button></td></tr>`).join("")}
      </table>` : `
      <div class="empty"><span class="big-emoji">📂</span><h3>No files here yet</h3>
       <p>Upload challenge artifacts with the button above, or create a writeup.</p></div>`}
      <div id="editor-pane" style="margin-top:16px"></div>`;
    body.querySelectorAll("[data-edit]").forEach(b =>
      b.addEventListener("click", () => openEditor(currentChallenge, b.dataset.edit)));
    body.querySelectorAll("[data-cs]").forEach(b =>
      b.addEventListener("click", () => runChecksec(currentChallenge, b.dataset.cs)));
    $("#up-go").addEventListener("click", async () => {
      const f = $("#up-file").files[0];
      if (!f) { $("#up-msg").textContent = "pick a file first"; return; }
      const fd = new FormData();
      fd.append("file", f);
      try {
        const r = await fetch("/api/upload?path=" + encodeURIComponent(currentChallenge),
                              { method: "POST", body: fd });
        const j = await r.json();
        if (!r.ok) throw new Error(j.error || "upload failed");
        toast(`Uploaded ${j.name} 📤`);
        showChallenge(currentChallenge);
      } catch (e) { $("#up-msg").textContent = e.message; toast(e.message, "error"); }
    });
  } else if (tab === "run") {
    const solvers = ch.solvers || [];
    body.innerHTML = solvers.length ? `
      <div class="toolbar">
        <select id="run-solver">${solvers.map(s => `<option>${esc(s)}</option>`).join("")}</select>
        <input type="text" id="run-args" placeholder="extra args (e.g. ./binary)" size="30">
        <button class="btn primary" id="run-btn">▶️ Run solver</button>
        <button class="btn danger" id="run-kill" disabled>⏹ Kill</button>
      </div>
      <div id="run-out"><span class="muted">Output will stream here…</span></div>
      <div id="run-flag"></div>`
    : `<div class="empty"><span class="big-emoji">⚙️</span><h3>No solver script yet</h3>
       <p>This challenge has no <code>solve*.py</code> / <code>exploit*.py</code>.
       Create one from the Files tab (or the New challenge template).</p></div>`;
    const rb = $("#run-btn");
    if (rb) rb.addEventListener("click", () => {
      startRun({ path: currentChallenge, solver: $("#run-solver").value, args: $("#run-args").value });
    });
  } else if (tab === "writeup") {
    if (!ch.has_writeup) {
      body.innerHTML = `<div class="empty"><span class="big-emoji">📝</span><h3>No writeup yet</h3>
        <p>Document the vulnerability and exploit chain — future you will thank you.</p>
        <p style="margin-top:14px"><button class="btn primary" id="wu-new">✏️ Create writeup.md</button></p></div>`;
      $("#wu-new").addEventListener("click", () => openEditor(currentChallenge, "writeup.md", ""));
    } else {
      body.innerHTML = "<p class='muted'>Loading writeup…</p>";
      api("/api/file?path=" + encodeURIComponent(currentChallenge + "/writeup.md"))
        .then(f => { body.innerHTML = `<div class="wu">${mdToHtml(f.content)}</div>
          <div class="toolbar"><button class="btn" id="wu-edit">✏️ Edit writeup</button></div>`;
          $("#wu-edit").addEventListener("click", () =>
            openEditor(currentChallenge, "writeup.md", f.content)); })
        .catch(e => body.innerHTML = `<p class="muted">${esc(e.message)}</p>`);
    }
  } else if (tab === "terminal") {
    body.innerHTML = `
      <div class="toolbar">
        <button class="btn primary" id="term-open">🖥️ Open terminal here</button>
        <button class="btn danger" id="term-close" disabled>⏹ Close</button>
        <span id="term-status" class="muted"></span>
      </div>
      <div id="term-out" tabindex="0"></div>
      <p class="hint" style="margin-top:8px">Click the terminal to focus, then type. Arrow keys, Tab, Ctrl+C work. Runs bash in this challenge's folder.</p>`;
    $("#term-open").addEventListener("click", () => openTerm(currentChallenge));
    $("#term-close").addEventListener("click", closeTerm);
    const out = $("#term-out");
    out.addEventListener("keydown", e => {
      if (!activeTerm) return;
      e.preventDefault();
      let seq = e.key;
      if (e.key === "Enter") seq = "\r";
      else if (e.key === "Backspace") seq = "\x7f";
      else if (e.key === "ArrowUp") seq = "\x1b[A";
      else if (e.key === "ArrowDown") seq = "\x1b[B";
      else if (e.key === "ArrowRight") seq = "\x1b[C";
      else if (e.key === "ArrowLeft") seq = "\x1b[D";
      else if (e.key === "Tab") seq = "\t";
      else if (e.ctrlKey && e.key.length === 1) seq = String.fromCharCode(e.key.charCodeAt(0) & 31);
      else if (e.key.length !== 1) return;
      api(`/api/term/${activeTerm}/write`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ data: seq }) });
    });
    out.focus();
  } else if (tab === "notes") {
    body.innerHTML = `
      <p class="sub">Private working notes for this challenge — ideas, payloads, links.</p>
      <textarea id="notes" placeholder="e.g. maybe the /api/export endpoint is injectable…">${esc(ch.tracker?.notes || "")}</textarea>
      <div class="toolbar" style="margin-top:10px"><button class="btn primary" id="notes-save">💾 Save notes</button></div>`;
    $("#notes-save").addEventListener("click", async () => {
      await api("/api/tracker", {
        method: "PUT", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: currentChallenge, notes: $("#notes").value }) });
      toast("Notes saved 💾");
    });
  }
}

// ------------------------------------------------------------ file editor

async function openEditor(chPath, fname, preset) {
  const pane = $("#editor-pane") || $("#tab-body");
  const full = chPath + "/" + fname;
  let content = preset;
  if (content === undefined) {
    try { content = (await api("/api/file?path=" + encodeURIComponent(full))).content; }
    catch (e) { toast(e.message, "error"); return; }
  }
  pane.innerHTML = `
    <h2 style="margin-top:4px">✏️ ${esc(fname)}</h2>
    <textarea id="editor" spellcheck="false"></textarea>
    <div class="toolbar" style="margin-top:10px">
      <button class="btn primary" id="ed-save">💾 Save file</button>
      <span id="ed-msg" class="muted"></span>
    </div>`;
  $("#editor").value = content;
  $("#ed-save").addEventListener("click", async () => {
    try {
      const r = await api("/api/file", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: full, content: $("#editor").value }) });
      toast(`${fname} saved (${r.bytes} bytes)`);
    } catch (e) { toast("Save failed: " + e.message, "error"); }
  });
}

// ------------------------------------------------------------ runs (SSE)

async function startRun(payload) {
  const out = $("#run-out"), flagBox = $("#run-flag");
  const killBtn = $("#run-kill");
  out.textContent = "";
  if (flagBox) flagBox.innerHTML = "";
  runSource?.close();
  try {
    const { job_id, argv, cwd } = await api("/api/run", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload) });
    out.textContent = `$ ${argv.join(" ")}   (in ${cwd}/)\n\n`;
    if (killBtn) {
      killBtn.disabled = false;
      killBtn.onclick = () => api("/api/kill/" + job_id, { method: "POST" });
    }
    runSource = new EventSource("/api/stream/" + job_id);
    runSource.onmessage = ev => {
      const d = JSON.parse(ev.data);
      if (d.line !== undefined) {
        const div = document.createElement("div");
        div.className = "run-line" + (/\{[^}]{1,200}\}/.test(d.line) ? " flag" : "");
        div.textContent = d.line;
        out.appendChild(div);
        out.scrollTop = out.scrollHeight;
      }
      if (d.done) {
        const rc = document.createElement("div");
        rc.className = "muted";
        rc.textContent = `\n— exit code ${d.returncode} —`;
        out.appendChild(rc);
        out.scrollTop = out.scrollHeight;
        runSource.close();
        runSource = null;
        if (killBtn) killBtn.disabled = true;
        if (d.flag) {
          toast("Flag captured! 🏴");
          if (flagBox) {
            flagBox.innerHTML = `<div class="flagbox">🏴 ${esc(d.flag)}
              <button class="btn sm primary" id="flag-save">💾 Save as solved</button></div>`;
            $("#flag-save").addEventListener("click", async () => {
              await api("/api/tracker", {
                method: "PUT", headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ path: currentChallenge, flag: d.flag, status: "solved" }) });
              toast("Flag saved — marked solved 🎉");
              if (flagBox) flagBox.innerHTML = "";
              loadChallenges();
            });
          }
        } else if (d.returncode !== 0) {
          toast(`Solver exited with code ${d.returncode}`, "error");
        }
      }
    };
  } catch (e) {
    out.textContent = "Error: " + e.message;
    toast(e.message, "error");
  }
}

// ------------------------------------------------------------ verify page

function showVerify() {
  view.innerHTML = `
    <h1>✅ Baseline verify</h1>
    <p class="sub">Re-runs <code>./verify.sh</code> — syntax-checks every solver in the repo and re-runs the known-good ones.</p>
    <div class="toolbar">
      <button class="btn primary big" id="v-run">▶️ Run verify.sh</button>
      <button class="btn danger" id="v-kill" disabled>⏹ Kill</button>
    </div>
    <div id="run-out"><span class="muted">Output will stream here…</span></div>
    <div id="run-flag"></div>`;
  currentChallenge = "";
  $("#v-run").addEventListener("click", () => startRun({ verify: true }));
}

// ------------------------------------------------------------ terminal

async function openTerm(path) {
  const out = $("#term-out"), status = $("#term-status");
  try {
    const t = await api("/api/term/open", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path }) });
    activeTerm = t.id;
    out.textContent = "";
    status.textContent = `bash in ${t.cwd} (pid ${t.pid}) — click the terminal, then type`;
    $("#term-open").disabled = true;
    $("#term-close").disabled = false;
    stopTermPolling();
    termPoll = setInterval(async () => {
      if (!activeTerm) return;
      try {
        const r = await api(`/api/term/${activeTerm}/read`);
        if (r.data) { out.textContent += r.data; out.scrollTop = out.scrollHeight; }
        if (!r.alive) {
          status.textContent = "shell exited";
          stopTermPolling();
        }
      } catch { stopTermPolling(); }
    }, 120);
  } catch (e) { status.textContent = "Error: " + e.message; toast(e.message, "error"); }
}

function stopTermPolling() { if (termPoll) { clearInterval(termPoll); termPoll = null; } }

async function closeTerm() {
  if (!activeTerm) return;
  stopTermPolling();
  try { await api(`/api/term/${activeTerm}/close`, { method: "POST" }); } catch {}
  activeTerm = null;
  const b1 = $("#term-open"), b2 = $("#term-close"), s = $("#term-status");
  if (b1) b1.disabled = false;
  if (b2) b2.disabled = true;
  if (s) s.textContent = "Closed";
}

// ------------------------------------------------------------ tiny markdown

function mdToHtml(md) {
  const lines = md.split("\n");
  let html = "", inCode = false, inList = false, para = [];
  const inline = s => esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*]+)\*/g, "<em>$1</em>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>');
  const flush = () => { if (para.length) { html += `<p>${para.map(inline).join(" ")}</p>`; para = []; } };
  for (const line of lines) {
    if (line.startsWith("```")) {
      if (inCode) { html += "</code></pre>"; inCode = false; }
      else { flush(); if (inList) { html += "</ul>"; inList = false; }
             html += "<pre><code>"; inCode = true; }
      continue;
    }
    if (inCode) { html += esc(line) + "\n"; continue; }
    const h = line.match(/^(#{1,4})\s+(.*)/);
    if (h) { flush(); if (inList) { html += "</ul>"; inList = false; }
             html += `<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`; continue; }
    if (/^\s*[-*]\s+/.test(line)) {
      flush();
      if (!inList) { html += "<ul>"; inList = true; }
      html += `<li>${inline(line.replace(/^\s*[-*]\s+/, ""))}</li>`;
      continue;
    }
    if (inList) { html += "</ul>"; inList = false; }
    if (!line.trim()) flush();
    else para.push(line.trim());
  }
  flush();
  if (inList) html += "</ul>";
  if (inCode) html += "</code></pre>";
  return html;
}

// ------------------------------------------------------------ boot

loadChallenges().then(route).catch(e => {
  view.innerHTML = `<div class="empty"><span class="big-emoji">💥</span>
    <h3>Startup error</h3><p>${esc(e.message)}</p></div>`;
});

/* Video Studio dashboard. Vanilla JS, hash routing, talks to helpers/studio_ui.py. */
const app = document.getElementById("app");
let STATE = null;
const fmt = (s) => { s = Math.max(0, +s || 0); const m = Math.floor(s / 60); return `${m}:${(s - m * 60).toFixed(2).padStart(5, "0")}`; };
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const md = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/`(.+?)`/g, "<code>$1</code>").replace(/\n/g, "<br>");
const toast = (msg) => { let t = document.querySelector(".toast"); if (!t) { t = document.createElement("div"); t.className = "toast"; document.body.appendChild(t); } t.textContent = msg; t.classList.add("show"); setTimeout(() => t.classList.remove("show"), 1600); };

async function loadState() { STATE = await (await fetch("/api/state")).json(); document.getElementById("clock").textContent = "scanned " + new Date(STATE.generated).toLocaleTimeString(); }

function setNav(name) { document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("active", a.dataset.nav === name)); }


/* ---------- Upload (clips + separate voice recordings) ---------- */
const MODE_HINT = { voiceover: "my recording drives the cut; the clips are footage under it", commentary: "the clip keeps its own sound; my voice rides on top and the clip ducks under me", clips: "talking-head clips, no separate audio" };
function uploadForm(folder, mode) {
  const m = mode || "voiceover";
  return `<form class="upload" data-folder="${esc(folder || "")}">
    ${folder ? "" : `<label>Name <input name="slug" placeholder="e.g. claude-code-hooks" required></label>`}
    <div class="modes">${Object.entries(MODE_HINT).map(([k, hint]) => `<label><input type="radio" name="mode" value="${k}" ${k === m ? "checked" : ""}> <b>${k}</b><span>${hint}</span></label>`).join("")}</div>
    <label>Video clips <input type="file" name="footage" accept="video/*,.mov,.mp4,.m4v,.mkv,.webm" multiple></label>
    <label>Voice recording <input type="file" name="voice" accept="audio/*,.mp3,.m4a,.wav,.aac,.flac,.ogg" multiple></label>
    <label>Voice starts at <input name="voice_offset_s" type="number" step="0.1" min="0" value="0" style="width:80px"> s into the clip <span class="muted">(commentary only)</span></label>
    <label>Notes for the edit <input name="notes" placeholder="what the voice says over which clip; anything to keep or cut"></label>
    <div class="row"><button class="primary" type="submit">${folder ? "Add files" : "Create video"}</button><progress value="0" max="100" hidden></progress><span class="muted upstatus"></span></div>
  </form>`;
}
function wireUpload(form) {
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const files = [...form.querySelectorAll("input[type=file]")].flatMap((i) => [...i.files]);
    const folder = form.dataset.folder;
    if (!files.length) return toast("pick at least one file");
    const prog = form.querySelector("progress"), st = form.querySelector(".upstatus");
    const xhr = new XMLHttpRequest();
    xhr.open("POST", folder ? "/api/upload/" + encodeURIComponent(folder) : "/api/upload");
    prog.hidden = false;
    xhr.upload.onprogress = (ev) => { if (ev.lengthComputable) prog.value = Math.round((ev.loaded / ev.total) * 100); };
    xhr.onload = async () => {
      let r = {}; try { r = JSON.parse(xhr.responseText); } catch (_) { /* not json */ }
      if (xhr.status !== 200 || r.error) { st.textContent = r.error || `upload failed (${xhr.status})`; prog.hidden = true; return; }
      toast(`saved to videos/${r.folder}` + (r.skipped.length ? ` · skipped ${r.skipped.join(", ")}` : ""));
      await loadState();
      const target = "#/video/" + encodeURIComponent(r.folder);
      if (location.hash === target) route(); else location.hash = target;
    };
    xhr.onerror = () => { st.textContent = "upload failed (network)"; prog.hidden = true; };
    st.textContent = `uploading ${files.length} file${files.length === 1 ? "" : "s"}… (${(files.reduce((a, f) => a + f.size, 0) / 1e6).toFixed(0)} MB)`;
    xhr.send(new FormData(form));
  });
}

/* ---------- New reel wizard (idea → type → goal → audience → review) ---------- */
const WIZ_STEPS = ["Idea", "Type", "Goal", "Audience", "Review"];
const slugOf = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 40).replace(/^-+|-+$/g, "");
let WIZ = null;

function kindCards(group, chosen, name) {
  return `<div class="kinds">${Object.entries(STATE.kinds[group] || {}).map(([k, v]) => `
    <label class="kind ${k === chosen ? "on" : ""}"><input type="radio" name="${name}" value="${k}" ${k === chosen ? "checked" : ""}>
      <b>${esc(v.label || k)}</b><span>${esc(v.hint || "")}</span></label>`).join("")}</div>`;
}

function wizardStep(step, w) {
  const kinds = STATE.kinds;
  switch (step) {
    case 0: return `
      <h2>What is the reel about?</h2>
      <p class="lead">One line. The writer turns it into a script you can read to camera.</p>
      <label class="field"><span>The idea</span><textarea name="idea" rows="2" placeholder="e.g. Scrapling turns Claude Code into a lead scraper in one MCP server" required>${esc(w.idea)}</textarea></label>
      <label class="field"><span>Folder name <em>videos/${esc(new Date().toISOString().slice(0, 10))}_<b id="slugprev">${esc(w.slug || slugOf(w.idea) || "…")}</b>/</em></span><input name="slug" value="${esc(w.slug)}" placeholder="auto from the idea"></label>
      <label class="field"><span>Links to read first <em>one per line: repo, docs, the page you will show</em></span><textarea name="links" rows="3">${esc(w.links)}</textarea></label>`;
    case 1: return `
      <h2>What kind of reel?</h2>
      <p class="lead">The type sets the rhythm: how often the screen changes and what the planner puts in the windows.</p>
      ${kindCards("types", w.type, "type")}
      ${(STATE.templates || []).length ? `<label class="field" style="margin-top:14px"><span>Template <em>the whole-video shape the writer follows; none = the type's default</em></span><select name="template" style="max-width:360px"><option value="">— none —</option>${STATE.templates.map((t) => `<option value="${esc(t.slug)}" ${t.slug === w.template ? "selected" : ""}>${esc(t.slug)}</option>`).join("")}</select></label>` : ""}`;
    case 2: return `
      <h2>What should it do?</h2>
      <p class="lead">The goal sets the hook, the length and the ending. One goal per reel.</p>
      ${kindCards("goals", w.goal, "goal")}`;
    case 3: return `
      <h2>Who is it for, and what do they get?</h2>
      <label class="field"><span>Audience <em>who, and what they already know</em></span><input name="audience" value="${esc(w.audience)}" placeholder="e.g. founders who use Claude Code but have never scraped anything"></label>
      <label class="field"><span>The offer <em>what you promise at the end</em></span><input name="offer" value="${esc(w.offer)}" placeholder="e.g. the setup steps as a PDF"></label>
      ${Object.keys(kinds.series || {}).length ? `<label class="field"><span>Series <em>which of the four this belongs to</em></span><select name="series" style="max-width:320px"><option value="">— none —</option>${Object.entries(kinds.series).map(([k, v]) => `<option value="${k}" ${k === w.series ? "selected" : ""}>${esc(v.label)}</option>`).join("")}</select></label>` : ""}
      ${w.goal === "comments" ? `<label class="field"><span>Comment keyword</span><input name="cta_keyword" value="${esc(w.cta_keyword)}" placeholder="e.g. Scrape" style="max-width:220px"></label>
      <label class="field"><span>The file the keyword sends <em>prompt, checklist or template, named</em></span><input name="deliverable" value="${esc(w.deliverable)}" placeholder="e.g. the one-page invoice-chaser prompt"></label>` : ""}
      <label class="field"><span>Anything else for the writer <em>tone, what to avoid, a line you want in</em></span><textarea name="notes" rows="3">${esc(w.notes)}</textarea></label>`;
    default: {
      const t = kinds.types[w.type] || {}, g = kinds.goals[w.goal] || {};
      return `
      <h2>Review</h2>
      <div class="review">
        <div class="idea">${esc(w.idea)}</div>
        <div class="row"><span class="pill kind-type">${esc(t.label || w.type)}</span><span class="pill kind-goal">${esc(g.label || w.goal)}</span><span class="muted mono">videos/${esc(new Date().toISOString().slice(0, 10))}_${esc(w.slug || slugOf(w.idea))}/</span></div>
        <div class="kv" style="margin-top:12px">
          <b>writer will</b><span>${esc(t.writer || "")} ${esc(g.writer || "")}</span>
          <b>planner will</b><span>${esc(t.planner || "")}</span>
          ${w.audience ? `<b>audience</b><span>${esc(w.audience)}</span>` : ""}
          ${w.offer ? `<b>offer</b><span>${esc(w.offer)}</span>` : ""}
          ${w.cta_keyword ? `<b>keyword</b><span>“${esc(w.cta_keyword)}”</span>` : ""}
          ${w.deliverable ? `<b>sends</b><span>${esc(w.deliverable)}</span>` : ""}
          ${w.template ? `<b>template</b><span>${esc(w.template)}</span>` : ""}
          ${w.links.trim() ? `<b>links</b><span>${esc(w.links.trim().split("\n").length)} to read</span>` : ""}
        </div>
      </div>
      <div class="next"><b>What happens next</b><ol><li>Create saves the plan to <code>edit/brief.json</code> and adds an <i>idea</i> line to the library.</li><li>In chat, say <code>write a script for videos/…</code>. The writer reads the plan and writes <code>script.md</code> with the assets to capture.</li><li>Drop the screens on the Plan tab, record from the script, upload the take, then <code>edit videos/…</code>.</li></ol></div>`;
    }
  }
}

function newReel() {
  setNav("");
  WIZ = WIZ || { step: 0, idea: "", slug: "", links: "", type: "", goal: "", audience: "", offer: "", cta_keyword: "", deliverable: "", template: "", notes: "", series: "" };
  const w = WIZ;
  app.innerHTML = `
    <div class="wizard">
      <ol class="steps">${WIZ_STEPS.map((s, i) => `<li class="${i === w.step ? "on" : i < w.step ? "done" : ""}"><span>${i + 1}</span>${s}</li>`).join("")}</ol>
      <form id="wiz" class="sheet">${wizardStep(w.step, w)}
        <div class="row wizbar"><button type="button" class="ghost" id="back" ${w.step === 0 ? "disabled" : ""}>← Back</button><span class="muted err" id="wizerr"></span><button class="primary" type="submit">${w.step === WIZ_STEPS.length - 1 ? "Create reel" : "Next →"}</button></div>
      </form>
    </div>`;
  const form = document.getElementById("wiz");
  const collect = () => { const fd = new FormData(form); for (const [k, v] of fd.entries()) w[k] = String(v).trim(); };
  const ideaEl = form.querySelector("[name=idea]");
  if (ideaEl) ideaEl.addEventListener("input", () => { document.getElementById("slugprev").textContent = w.slug || slugOf(ideaEl.value) || "…"; });
  form.querySelectorAll(".kind input").forEach((r) => r.addEventListener("change", () => { form.querySelectorAll(".kind").forEach((k) => k.classList.toggle("on", k.querySelector("input").checked)); }));
  document.getElementById("back").addEventListener("click", () => { collect(); w.step -= 1; newReel(); });
  form.addEventListener("submit", async (e) => {
    e.preventDefault(); collect();
    const err = document.getElementById("wizerr");
    if (w.step === 0 && !w.idea) return (err.textContent = "write the idea first");
    if (w.step === 1 && !w.type) return (err.textContent = "pick a type");
    if (w.step === 2 && !w.goal) return (err.textContent = "pick a goal");
    if (w.step < WIZ_STEPS.length - 1) { w.step += 1; return newReel(); }
    const r = await (await fetch("/api/reel/new", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...w, slug: w.slug || slugOf(w.idea) }) })).json();
    if (r.error) return (err.textContent = r.error);
    WIZ = null; toast(`created videos/${r.folder}`); await loadState(); location.hash = "#/video/" + encodeURIComponent(r.folder);
  });
}

/* ---------- Plan tab (brief + script + assets checklist) ---------- */
const NEXT_STEP = {
  idea: (f) => `Say in chat: <code>write a script for videos/${esc(f)}</code>. The writer reads this plan and writes the script plus the assets to capture.`,
  scripted: (f, d) => {
    const r = d.script_review, choice = (d.plan || {}).hook_choice, sv = d.script_verdict;
    if (sv && sv.verdict === "rejected" && !sv.stale) return `You rejected this script. Say in chat: <code>rewrite the rejected scripts</code>. The writer applies your reason to every rejected script and lists what changed.`;
    if (!r) return `Say in chat: <code>review the script for videos/${esc(f)}</code>. The script critic audits the hook, the beats and the CTA against the brand rules and writes three hooks to pick from.`;
    if (r.verdict !== "RECORD" && !choice) return `Pick a hook below (or keep the current one), then say <code>apply the review for videos/${esc(f)}</code>.`;
    if (r.verdict !== "RECORD") return `Say in chat: <code>apply the review for videos/${esc(f)}</code>. The writer puts hook ${esc(choice === "keep" ? "(current)" : choice)} in and applies the fixes, then clears this review; review again until RECORD.`;
    return `Capture every asset in the list below (drop each on its row), then record from “Say this”.`;
  },
  assets: (f) => `Record the take from the script, then upload it under <b>Add files</b> on the right. Then say <code>edit videos/${esc(f)}</code>.`,
  raw: (f) => `Say in chat: <code>edit videos/${esc(f)}</code>.`,
};
const VERDICT_PILL = { approved: "v-record", rejected: "v-rewrite" };
function verdictCard(d) {
  const sv = d.script_verdict;
  if (!d.script) return "";
  return `<div class="panel sverdict ${sv ? esc(sv.verdict) : ""}">
      <div class="row" style="justify-content:space-between"><h3 style="margin:0">Script verdict ${sv ? `<span class="pill verdict ${VERDICT_PILL[sv.verdict] || ""}">${esc(sv.verdict)}</span>` : ""}${sv && sv.stale ? `<span class="pill stale" title="script.md changed since your verdict">stale</span>` : ""}</h3>${sv ? `<span class="muted">${esc(new Date(sv.at).toLocaleString())}</span>` : ""}</div>
      ${sv && sv.reason ? `<p class="reason">${esc(sv.reason)}</p>` : ""}
      ${sv && sv.stale ? `<div class="muted">Script changed since your verdict. Judge the new version.</div>` : sv ? "" : `<div class="muted">Approve it, or reject it with the reason. The writer reads the reason when you say <code>rewrite the rejected scripts</code>.</div>`}
      <div class="row" style="margin-top:10px"><button class="primary" id="approvescript">Approve</button><button id="rejectscript">Reject</button></div>
      <form id="rejectf" class="notes" hidden style="margin-top:10px">
        <textarea name="reason" maxlength="1000" placeholder="What is wrong with it? One or two sentences the writer can act on."></textarea>
        <div class="row" style="margin-top:6px"><button class="primary" type="submit">Save rejection</button><button type="button" class="ghost" id="cancelreject">cancel</button></div>
      </form>
    </div>`;
}
const scriptSections = (text) => { const out = {}; let key = "_"; (text || "").split("\n").forEach((l) => { if (l.startsWith("## ")) { key = l.slice(3).trim().toLowerCase(); out[key] = []; } else (out[key] = out[key] || []).push(l); }); return Object.fromEntries(Object.entries(out).map(([k, v]) => [k, v.join("\n").trim()])); };

function planTab(d, folder) {
  const p = d.plan, kinds = STATE.kinds;
  const t = p ? kinds.types[p.type] || {} : {}, g = p ? kinds.goals[p.goal] || {} : {};
  const sec = scriptSections(d.script_text);
  const say = sec["say this (read to camera)"] || sec["say this"] || "";
  const notes = sec["recording notes"] || "";
  const next = NEXT_STEP[d.status];
  const a = d.assets || { rows: [], extra: [], complete: false };
  const rv = d.script_review, choice = p ? p.hook_choice : "";
  const review = rv ? `<div class="panel review">
      <div class="row" style="justify-content:space-between"><h3 style="margin:0">Script review <span class="pill verdict v-${esc((rv.verdict || "").toLowerCase().replace(/\s+/g, "-"))}">${esc(rv.verdict || "")}</span></h3>${rv.updated ? `<span class="muted">${esc(new Date(rv.updated).toLocaleString())}</span>` : ""}</div>
      ${(rv.fixes || []).length ? `<ol class="fixes">${rv.fixes.map((x) => `<li>${esc(x)}</li>`).join("")}</ol>` : ""}
      <div class="muted" style="margin:10px 0 6px">Pick the hook, then say <code>apply the review for videos/${esc(folder)}</code>.</div>
      <div class="hooks">${(rv.hooks || []).map((h) => `<button class="hook ${choice === h.id ? "on" : ""}" data-hook="${esc(h.id)}"><b>${esc(h.id)} · ${esc(h.kind || "")}</b><span class="text">“${esc(h.text)}”</span><span>${esc(h.why || "")}</span></button>`).join("")}
        <button class="hook keep ${choice === "keep" ? "on" : ""}" data-hook="keep"><b>keep</b><span class="text">the hook as written</span><span>${esc((say.split("\n").find(Boolean) || "").replace(/\[pause\]|\(|\)/g, ""))}</span></button></div>
      ${rv.measured ? `<div class="row measured muted">${Object.entries(rv.measured).map(([k, v]) => `<span><b>${esc(v)}</b> ${esc(k.replace(/_/g, " "))}</span>`).join("")}</div>` : ""}
    </div>` : "";
  const dropped = a.rows.filter((r) => r.dropped).length;
  return `
    ${p ? `<div class="panel plan">
      <div class="row" style="justify-content:space-between"><h3 style="margin:0">Plan</h3><button class="ghost" id="editplan">edit</button></div>
      <div class="idea">${esc(p.idea)}</div>
      <div class="row" style="margin:8px 0"><span class="pill kind-type">${esc(t.label || p.type)}</span><span class="pill kind-goal">${esc(g.label || p.goal)}</span>${p.cta_keyword ? `<span class="pill">“${esc(p.cta_keyword)}”</span>` : ""}</div>
      <div class="kv">${p.audience ? `<b>audience</b><span>${esc(p.audience)}</span>` : ""}${p.offer ? `<b>offer</b><span>${esc(p.offer)}</span>` : ""}${(p.links || []).length ? `<b>links</b><span>${p.links.map((l) => `<a href="${esc(l)}" target="_blank" rel="noopener" style="color:var(--accent-2)">${esc(l)}</a>`).join("<br>")}</span>` : ""}${p.notes ? `<b>notes</b><span>${esc(p.notes)}</span>` : ""}<b>writer</b><span class="muted">${esc(t.writer || "")} ${esc(g.writer || "")}</span></div>
      <form id="planf" class="upload" hidden>
        <label>Idea <textarea name="idea" rows="2">${esc(p.idea)}</textarea></label>
        <div class="row"><label>Type <select name="type">${Object.entries(kinds.types).map(([k, v]) => `<option value="${k}" ${k === p.type ? "selected" : ""}>${esc(v.label)}</option>`).join("")}</select></label>
        <label>Goal <select name="goal">${Object.entries(kinds.goals).map(([k, v]) => `<option value="${k}" ${k === p.goal ? "selected" : ""}>${esc(v.label)}</option>`).join("")}</select></label></div>
        <label>Audience <input name="audience" value="${esc(p.audience || "")}"></label>
        <label>Offer <input name="offer" value="${esc(p.offer || "")}"></label>
        <label>Keyword <input name="cta_keyword" value="${esc(p.cta_keyword || "")}" style="width:140px"></label>
        <label>Links <textarea name="links" rows="2">${esc((p.links || []).join("\n"))}</textarea></label>
        <label>Notes <textarea name="notes" rows="2">${esc(p.notes || "")}</textarea></label>
        <div class="row"><button class="primary" type="submit">Save plan</button><button type="button" class="ghost" id="cancelplan">cancel</button></div>
      </form>
    </div>` : `<div class="empty">No plan for this reel. It was created before the funnel existed, or by dropping clips. <a href="#/new" style="color:var(--accent)">Start a new reel</a> to plan one.</div>`}
    ${next ? `<div class="next"><b>Next step</b><p>${next(folder, d)}</p></div>` : ""}
    ${review}
    ${say ? `<div class="panel"><h3>Say this <span class="muted">(read to camera)</span></h3><div class="say">${say.split("\n").filter(Boolean).map((l) => `<p>${esc(l).replace(/\[pause\]/g, '<span class="pause">pause</span>').replace(/\(([^)]+)\)/g, '<b>$1</b>')}</p>`).join("")}</div></div>` : d.script ? "" : `<div class="muted" style="margin:0 0 14px">No script yet.</div>`}
    ${verdictCard(d)}
    ${d.script ? `<div class="panel"><div class="row" style="justify-content:space-between"><h3 style="margin:0">Assets to capture <span class="muted">${dropped}/${a.rows.length} dropped${a.complete ? " · complete" : ""}</span></h3></div>
      ${a.rows.length ? `<table class="assets"><tr><th>#</th><th>file</th><th>what</th><th>highlight on</th><th>type</th><th>status</th></tr>${a.rows.map((r) => `<tr class="${r.dropped ? "ok" : ""}"><td class="mono">${esc(r.n)}</td><td class="mono">${esc(r.file)}</td><td>${esc(r.what)}</td><td>${esc(r.highlight)}</td><td class="muted">${esc(r.type)}</td>
        <td>${r.dropped ? `<a href="${r.url}" target="_blank" class="dropped">${/\.(png|jpe?g|gif|webp)$/i.test(r.dropped) ? `<img src="${r.url}" alt="">` : "▶"} ${esc(r.dropped)}</a>` : `<form class="drop" data-beat="${esc(r.n)}"><input type="file" name="file" accept="image/*,video/*,.png,.jpg,.jpeg,.gif,.webp,.mp4,.mov,.webm" required><button type="submit">drop</button></form>`}</td></tr>`).join("")}</table>` : `<div class="muted">The script has no assets table.</div>`}
      <form class="drop other" data-beat=""><span class="muted">Other files for this reel</span><input type="file" name="file" multiple accept="image/*,video/*"><button type="submit">add</button></form>
      ${a.extra.length ? `<div class="row extra">${a.extra.map((x) => `<a href="${x.url}" target="_blank" class="dropped">${esc(x.name)}</a>`).join("")}</div>` : ""}
    </div>` : ""}
    ${notes ? `<div class="panel"><h3>Recording notes</h3><pre>${esc(notes)}</pre></div>` : ""}
    ${d.script_text ? `<details class="panel"><summary>Full script.md</summary><pre>${esc(d.script_text)}</pre></details>` : ""}`;
}

function wirePlanTab(folder, reload) {
  const planf = document.getElementById("planf"), editb = document.getElementById("editplan");
  if (editb) editb.addEventListener("click", () => { planf.hidden = !planf.hidden; });
  const cancel = document.getElementById("cancelplan");
  if (cancel) cancel.addEventListener("click", () => { planf.hidden = true; });
  if (planf) planf.addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(planf).entries());
    const r = await (await fetch("/api/plan/" + encodeURIComponent(folder), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })).json();
    toast(r.error ? r.error : "plan saved"); if (!r.error) reload();
  });
  wireVerdict(folder, reload);
  document.querySelectorAll("button.hook").forEach((b) => b.addEventListener("click", async () => {
    const r = await (await fetch("/api/hook/" + encodeURIComponent(folder), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ hook: b.dataset.hook }) })).json();
    toast(r.error ? r.error : `hook ${b.dataset.hook} chosen`); if (!r.error) reload();
  }));
  document.querySelectorAll("form.drop").forEach((f) => f.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(f); fd.set("beat", f.dataset.beat);
    if (![...f.querySelector("input[type=file]").files].length) return toast("pick a file");
    const r = await (await fetch("/api/assets/" + encodeURIComponent(folder), { method: "POST", body: fd })).json();
    toast(r.error ? r.error : `saved ${r.saved.join(", ")}` + (r.skipped.length ? ` · skipped ${r.skipped.join(", ")}` : "")); if (!r.error) reload();
  }));
}

async function postVerdict(folder, verdict, reason) {
  const r = await (await fetch("/api/verdict/" + encodeURIComponent(folder), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ verdict, reason }) })).json();
  toast(r.error ? r.error : `script ${verdict}`);
  return !r.error;
}
function wireVerdict(folder, reload) {
  const approve = document.getElementById("approvescript"), reject = document.getElementById("rejectscript"), form = document.getElementById("rejectf");
  if (!approve) return;
  approve.addEventListener("click", async () => { if (await postVerdict(folder, "approved", "")) reload(); });
  reject.addEventListener("click", () => { form.hidden = false; form.querySelector("textarea").focus(); });
  document.getElementById("cancelreject").addEventListener("click", () => { form.hidden = true; });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const reason = form.querySelector("textarea").value.trim();
    if (!reason) return toast("a rejection needs a reason");
    if (await postVerdict(folder, "rejected", reason)) reload();
  });
}

/* Approve / Reject straight from a library card (the card is a link, so clicks inside stop there). */
function libVerdict(x) {
  const v = x.verdict;
  const label = v ? (v.stale ? "script changed, judge again" : v.verdict === "approved" ? "you approved it" : "you rejected it") : "read it, then judge it";
  return `<div class="libverdict" data-folder="${esc(x.folder)}">
      <div class="row"><button class="primary lv-approve">Approve</button><button class="lv-reject">Reject</button><span class="muted lv-label">${esc(label)}</span></div>
      <div class="lv-form" hidden><textarea maxlength="1000" placeholder="Why? One or two sentences the writer can act on."></textarea>
        <div class="row"><button class="primary lv-save">Save rejection</button><button class="ghost lv-cancel">cancel</button></div></div>
    </div>`;
}
function wireLibVerdicts() {
  document.querySelectorAll(".libverdict").forEach((box) => box.addEventListener("click", async (e) => {
    if (e.target.tagName === "TEXTAREA") { e.preventDefault(); e.stopPropagation(); return; }
    e.preventDefault(); e.stopPropagation();
    const folder = box.dataset.folder, form = box.querySelector(".lv-form"), cls = e.target.classList;
    const refresh = async () => { await loadState(); library(); };
    if (cls.contains("lv-approve")) { if (await postVerdict(folder, "approved", "")) refresh(); }
    else if (cls.contains("lv-reject")) { form.hidden = false; form.querySelector("textarea").focus(); }
    else if (cls.contains("lv-cancel")) { form.hidden = true; }
    else if (cls.contains("lv-save")) {
      const reason = form.querySelector("textarea").value.trim();
      if (!reason) return toast("a rejection needs a reason");
      if (await postVerdict(folder, "rejected", reason)) refresh();
    }
  }));
}

/* ---------- Library ---------- */
function library() {
  setNav("library");
  const v = STATE.videos;
  const done = v.filter((x) => x.status === "done").length;
  const planned = v.filter((x) => ["idea", "scripted", "assets"].includes(x.status)).length;
  app.innerHTML = `
    <h1>Library</h1><div class="sub">${v.length} reel${v.length === 1 ? "" : "s"} · ${planned} in planning · ${done} done · ${STATE.cards.length}/12 cards · ${STATE.inbox.length} drop${STATE.inbox.length === 1 ? "" : "s"} in the inbox</div>
    <div class="start"><a class="cta" href="#/new"><b>＋ New reel</b><span>idea → type → goal → script → assets → record</span></a>
      <details class="panel" id="newvideo"><summary><b>Just upload clips</b> <span class="muted">— a take or phone clips without a plan, plus a separate voice file if you recorded one</span></summary>${uploadForm(null)}</details></div>
    ${ideasPanel()}
    <div class="grid">${v.map((x, i) => `
      <a class="card" href="#/video/${encodeURIComponent(x.folder)}" style="animation-delay:${i * 40}ms">
        <div class="thumb ${x.clips[0] && x.clips[0].height > x.clips[0].width ? "vertical" : ""}" style="${x.thumb ? `background-image:url('${x.thumb}')` : ""}">
          ${x.duration || (x.clips[0] && x.clips[0].duration) ? `<span class="dur">${fmt(x.duration || x.clips[0].duration)}</span>` : ""}
        </div>
        <div class="body">
          <div class="title">${esc(x.slug)}</div>
          <div class="row"><span class="pill status-${esc(x.status)}">${esc(x.status)}</span>${x.verdict ? `<span class="pill ${VERDICT_PILL[x.verdict.verdict] || ""}" title="${x.verdict.stale ? "script changed since your verdict" : "script " + esc(x.verdict.verdict)}">${x.verdict.verdict === "approved" ? "✓" : "✕"} ${esc(x.verdict.verdict)}${x.verdict.stale ? " · stale" : ""}</span>` : ""}<span class="muted">${esc(x.date)}</span>${x.plan ? `<span class="pill kind-type">${esc((STATE.kinds.types[x.plan.type] || {}).label || x.plan.type)}</span><span class="pill kind-goal">${esc((STATE.kinds.goals[x.plan.goal] || {}).label || x.plan.goal)}</span>` : `<span class="muted">· ${x.clips.length} clip${x.clips.length === 1 ? "" : "s"}</span>`}${x.voice && x.voice.length ? `<span class="pill kind-sound" title="${esc(x.brief ? x.brief.mode : "")}">🎙 ${x.brief ? esc(x.brief.mode) : "voice"}</span>` : ""}</div>
          ${x.plan ? `<div class="ideaLine">${esc(x.plan.idea)}</div>` : x.note ? `<div class="muted" style="margin-top:6px;font-size:13px">${esc(x.note)}</div>` : ""}
          ${x.script && x.status !== "archived" ? libVerdict(x) : ""}
          <div class="dots" title="plan · script · assets · clips · transcript · EDL · scenes · captions · sound · critic">
            ${[!!x.plan, x.script, x.assets_n > 0, x.clips.length > 0].map((on) => `<span class="dot plan ${on ? "on" : ""}"></span>`).join("")}${["takes_packed.md", "edl.json", "scenes.json", "master.ass", "sound.json", "critic.md"].map((k) => `<span class="dot ${x.has[k] ? "on" : ""}"></span>`).join("")}
          </div>
        </div>
      </a>`).join("")}
      ${v.length === 0 ? `<div class="empty">No videos yet. Use “New video” above or drop clips into <code>videos/YYYY-MM-DD_slug/</code>.</div>` : ""}
    </div>`;
  wireUpload(document.querySelector("#newvideo form"));
  wireLibVerdicts();
  if (v.length === 0) document.getElementById("newvideo").open = true;
  document.querySelectorAll("button.startidea").forEach((b) => b.addEventListener("click", async () => {
    b.disabled = true;
    const r = await (await fetch("/api/ideas/start", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: b.dataset.id }) })).json();
    if (r.error) { b.disabled = false; return toast(r.error); }
    toast(`created videos/${r.folder}`); await loadState(); location.hash = "#/video/" + encodeURIComponent(r.folder);
  }));
}

/* ---------- Ideas queue (ideas/queue.json, written by the ideas agent) ---------- */
function ideasPanel() {
  const q = STATE.ideas || { items: [] }, kinds = STATE.kinds;
  const queued = q.items.filter((i) => (i.status || "queued") === "queued");
  const started = q.items.filter((i) => i.status === "started").length;
  if (!q.items.length) return `<details class="panel ideas"><summary><b>Ideas queue</b> <span class="muted">— empty. Say <code>plan ideas</code> in chat; the ideas agent writes <code>ideas/queue.json</code>.</span></summary></details>`;
  const weeks = [...new Set(queued.map((i) => i.week))].sort((a, b) => a - b);
  return `<details class="panel ideas" open><summary><b>Ideas queue</b> <span class="muted">— ${queued.length} queued · ${started} started · <b>Start</b> creates the reel with the plan filled in</span></summary>
    ${weeks.map((wk) => `<div class="week"><h4>Week ${esc(wk)}</h4><table class="queue">${queued.filter((i) => i.week === wk).map((i) => `<tr>
      <td class="mono muted">${esc(i.id)}</td>
      <td><div class="hook">“${esc(i.hook)}”</div><div class="muted small">${esc(i.idea)}</div>${i.plain ? `<details class="plain"><summary>in plain words</summary><dl>${["today", "after", "build", "see"].filter((k) => i.plain[k]).map((k) => `<dt>${k}</dt><dd>${esc(i.plain[k])}</dd>`).join("")}</dl></details>` : ""}</td>
      <td>${i.job ? `<span class="pill job">${esc(((kinds.jobs || {})[i.job] || {}).label || i.job)}</span><br>` : ""}<span class="pill">${esc((kinds.series[i.series] || {}).label || i.series || "")}</span>${i.hook_mode ? `<div class="muted small">${esc(i.hook_mode)}-led</div>` : ""}</td>
      <td class="muted small">${esc(i.for || i.person || "")}</td>
      <td><span class="pill kind-type">${esc((kinds.types[i.type] || {}).label || i.type)}</span> <span class="pill kind-goal">${esc((kinds.goals[i.goal] || {}).label || i.goal)}</span>${i.cta_keyword ? ` <span class="pill">“${esc(i.cta_keyword)}”</span>` : ""}</td>
      <td class="muted small">${esc(i.needs || "")}</td>
      <td><button class="primary startidea" data-id="${esc(i.id)}">Start</button></td></tr>`).join("")}</table></div>`).join("")}
  </details>`;
}

/* ---------- Video ---------- */
async function video(folder) {
  setNav("library");
  app.innerHTML = `<div class="loading">Loading ${esc(folder)}…</div>`;
  const d = await (await fetch("/api/video/" + encodeURIComponent(folder))).json();
  if (d.error) { app.innerHTML = `<div class="empty">${esc(d.error)}</div>`; return; }
  const edl = d.edl && !d.edl._error ? d.edl : null;
  const scenes = d.scenes && d.scenes.stretches ? d.scenes : null;
  const dur = +(edl && edl.total_duration_s) || (d.captions.length ? d.captions[d.captions.length - 1].end : 0) || 1;
  let notes = (d.feedback && d.feedback.notes) || [];

  const verdictMatch = /VERDICT:\s*(PASS|FIX FIRST|FAIL)/.exec(d.critic || "");
  const verdict = verdictMatch ? verdictMatch[1] : null;
  const vcls = verdict ? verdict.split(" ")[0] : "";

  const beats = edl ? (() => { let off = 0; return edl.ranges.map((r) => { const s = off; const len = +r.end - +r.start; off += len; return { s, e: off, ...r }; }); })() : [];
  const stretches = scenes ? scenes.stretches : [];
  const payoffs = stretches.filter((s) => s.graphic && s.graphic.payoff_t != null);
  const sfx = d.sound && d.sound.effects ? d.sound.effects : [];

  app.innerHTML = `
    <a class="muted" href="#/reels">← Reels</a>
    <div class="row" style="margin:8px 0 4px"><h1 style="margin:0">${esc(d.slug)}</h1><span class="pill status-${esc(d.status)}">${esc(d.status)}</span>${verdict ? `<span class="verdict ${vcls}">critic: ${verdict}</span>` : ""}</div>
    <div class="sub">${esc(d.date)} · ${d.clips.length} source clip${d.clips.length === 1 ? "" : "s"}${d.preview_name ? ` · showing <code>${esc(d.preview_name)}</code>` : ""}${d.note ? ` · ${esc(d.note)}` : ""}</div>
    <div class="video-layout">
      <div>
        ${d.preview ? `<div class="player"><video id="vid" controls preload="metadata" src="${d.preview}"></video></div>` : `<div class="empty">No preview rendered yet. ${d.clips.length ? `Say <b>"edit videos/${esc(d.folder)}"</b> to start.` : d.plan ? "No take uploaded yet; the Plan tab says what comes next." : "No clips in this folder."}</div>`}
        <div class="timeline" id="tl" ${beats.length || stretches.length || d.captions.length ? "" : "hidden"}>
          ${beats.length ? `<div class="track" style="margin-top:14px"><span class="label">cuts · ${beats.length} ranges</span>${beats.map((b) => `<div class="seg beat" data-t="${b.s}" style="left:${(b.s / dur) * 100}%;width:${((b.e - b.s) / dur) * 100}%" title="${esc(b.beat)} · ${esc(b.source)} ${(+b.start).toFixed(2)}–${(+b.end).toFixed(2)}\n${esc(b.quote || "")}">${esc(b.beat || "")}</div>`).join("")}</div>` : ""}
          ${stretches.length ? `<div class="track" style="margin-top:18px"><span class="label">scenes</span>${stretches.map((s) => `<div class="seg" data-t="${s.start}" style="left:${(s.start / dur) * 100}%;width:${((s.end - s.start) / dur) * 100}%;background:var(--${esc(s.layout)},#333)" title="${esc(s.id)} ${esc(s.layout)}${s.graphic ? " · " + esc(s.graphic.slot) + " · " + esc(s.graphic.brief || "") : ""}">${esc(s.layout)}${s.graphic ? " ✦" : ""}</div>`).join("")}
            ${payoffs.map((s) => `<div class="mark payoff" data-t="${s.graphic.payoff_t}" style="left:${(s.graphic.payoff_t / dur) * 100}%"><span class="tip">payoff “${esc(s.graphic.payoff_word)}” @ ${fmt(s.graphic.payoff_t)}</span></div>`).join("")}</div>` : ""}
          ${d.captions.length ? `<div class="track" style="margin-top:18px"><span class="label">captions · ${d.captions.length} word events</span>${d.captions.map((c, i) => `<div class="seg cue" data-i="${i}" data-t="${c.start}" style="left:${(c.start / dur) * 100}%;width:${Math.max(0.15, ((c.end - c.start) / dur) * 100)}%" title="${esc(c.text)}"></div>`).join("")}</div>` : ""}
          ${sfx.length || notes.length ? `<div class="track" style="margin-top:18px;background:transparent"><span class="label">sound · notes</span>
            ${sfx.map((f) => `<div class="mark sfx" data-t="${f.contact_s}" style="left:${(f.contact_s / dur) * 100}%"><span class="tip">${esc(f.effect)} @ ${fmt(f.contact_s)} · ${esc(f.event || "")}</span></div>`).join("")}
            <span id="notemarks"></span></div>` : ""}
          <div class="playhead" id="ph" style="left:14px"></div>
          <div class="ruler"><span>0:00</span><span>${fmt(dur / 2)}</span><span>${fmt(dur)}</span></div>
        </div>
        <div id="cue" class="muted" style="margin-top:8px;min-height:22px;font-size:18px;font-weight:700"></div>

        <div class="tabs" id="tabs">${["Plan", "Cut", "Scenes", "Sound", "Captions", "Animations", "Critic", "Numbers", "Transcript", "Memory"].map((t) => `<button data-tab="${t}">${t}</button>`).join("")}</div>
        <div id="tabbody"></div>
      </div>
      <aside>
        <div class="panel notes">
          <h3>Notes for “apply my notes”</h3>
          <div class="muted" style="font-size:13px;margin-bottom:8px">Pause where something is wrong, write the note, add. Saved to <code>edit/feedback.json</code>.</div>
          <textarea id="notetext" placeholder="e.g. cut is late, caption hides the number, music too loud here"></textarea>
          <div class="row" style="margin-top:8px"><button class="primary" id="addnote">Add at <span id="notet">0:00.00</span></button><button class="ghost" id="clearnotes" title="Remove all notes">clear</button></div>
          <div id="notelist"></div>
        </div>
        <div class="panel">
          <h3>Sources</h3>
          ${d.brief ? `<div class="row" style="margin-bottom:10px"><span class="pill kind-sound">${esc(d.brief.mode)}</span><span class="muted" style="font-size:12px">${esc(MODE_HINT[d.brief.mode] || "")}</span></div>` : ""}
          ${d.clips.map((c) => `<div class="kv" style="margin-bottom:8px"><b>${esc(c.name)}</b><span class="mono">${c.width}×${c.height} · ${c.fps} fps · ${fmt(c.duration)} · ${c.size_mb} MB</span></div>`).join("") || `<span class="muted">no clips</span>`}
          ${(d.voice || []).map((v) => `<div class="kv" style="margin-top:8px"><b>🎙 ${esc(v.name)}</b><span class="mono">${fmt(v.duration)} · ${v.size_mb} MB</span></div><audio controls preload="none" src="${v.url}" style="width:100%;height:32px;margin:4px 0 6px"></audio>`).join("")}
          ${d.brief ? `<form id="brieff" class="upload" style="margin-top:10px">
            <label>Mode <select name="mode">${Object.keys(MODE_HINT).map((k) => `<option value="${k}" ${d.brief.mode === k ? "selected" : ""}>${k}</option>`).join("")}</select></label>
            <label>Voice starts at <input name="voice_offset_s" type="number" step="0.1" min="0" value="${+d.brief.voice_offset_s || 0}" style="width:80px"> s</label>
            <label>Notes <input name="notes" value="${esc(d.brief.notes || "")}"></label>
            <button type="submit">Save brief</button></form>` : ""}
          <details style="margin-top:12px"><summary>Add files</summary>${uploadForm(d.folder, d.brief ? d.brief.mode : "clips")}</details>
        </div>
        <div class="panel">
          <h3>Artifacts</h3>
          <div class="kv">${Object.entries(d.has).map(([k, v]) => `<b>${esc(k)}</b><span style="color:${v ? "var(--ok)" : "var(--muted)"}">${v ? "✓" : "—"}</span>`).join("")}</div>
        </div>
      </aside>
    </div>`;

  wireUpload(document.querySelector("aside .upload[data-folder]"));
  const brieff = document.getElementById("brieff");
  if (brieff) brieff.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(brieff);
    const r = await (await fetch("/api/brief/" + encodeURIComponent(folder), { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: fd.get("mode"), voice_offset_s: +fd.get("voice_offset_s") || 0, notes: fd.get("notes") }) })).json();
    toast(r.error ? r.error : "brief saved");
  });
  const vid = document.getElementById("vid");
  const tl = document.getElementById("tl");
  const ph = document.getElementById("ph");
  const cueEl = document.getElementById("cue");
  const seek = (t) => { if (vid) { vid.currentTime = +t; vid.play().catch(() => {}); } };
  tl.querySelectorAll("[data-t]").forEach((el) => el.addEventListener("click", (e) => { e.stopPropagation(); seek(el.dataset.t); }));
  const inner = () => { const r = tl.getBoundingClientRect(); return { left: 14, width: r.width - 28 }; };
  tl.addEventListener("click", (e) => { const r = tl.getBoundingClientRect(); const { left, width } = inner(); seek(Math.max(0, Math.min(dur, ((e.clientX - r.left - left) / width) * dur))); });
  const paint = (t) => {
    const { left, width } = inner();
    ph.style.left = left + (t / dur) * width + "px";
    document.getElementById("notet").textContent = fmt(t);
    const ev = d.captions.find((c) => t >= c.start && t < c.end);
    cueEl.innerHTML = ev ? ev.text.split(" ").map((w, i) => (i === ev.hl ? `<span style="color:var(--accent);font-size:1.12em">${esc(w)}</span>` : esc(w))).join(" ") : "";
    tl.querySelectorAll(".seg.cue").forEach((el) => el.classList.toggle("hl", ev && d.captions[+el.dataset.i] === ev));
  };
  if (vid) vid.addEventListener("timeupdate", () => paint(vid.currentTime));
  paint(0);

  /* notes */
  const renderNotes = () => {
    document.getElementById("notelist").innerHTML = notes.length ? notes.map((n, i) => `
      <div class="note ${n.done ? "done" : ""}"><span class="t" data-t="${n.t}">${fmt(n.t)}</span><span class="text">${esc(n.text)}</span><span class="x" data-i="${i}" title="remove">✕</span></div>`).join("")
      : `<div class="muted" style="padding-top:10px;font-size:13px">No notes yet.</div>`;
    document.querySelectorAll("#notelist .t").forEach((el) => el.addEventListener("click", () => seek(el.dataset.t)));
    document.querySelectorAll("#notelist .x").forEach((el) => el.addEventListener("click", () => { notes = notes.filter((_, i) => i !== +el.dataset.i); save(); }));
    const nm = document.getElementById("notemarks");
    if (nm) nm.innerHTML = notes.map((n) => `<div class="mark note" data-t="${n.t}" style="left:${(n.t / dur) * 100}%"><span class="tip">${esc(n.text)}</span></div>`).join("");
    if (nm) nm.querySelectorAll("[data-t]").forEach((el) => el.addEventListener("click", (e) => { e.stopPropagation(); seek(el.dataset.t); }));
  };
  const save = async () => {
    const r = await (await fetch("/api/feedback/" + encodeURIComponent(folder), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ notes }) })).json();
    renderNotes(); toast(r.ok ? "saved to edit/feedback.json" : "save failed");
  };
  document.getElementById("addnote").addEventListener("click", () => {
    const ta = document.getElementById("notetext"); const text = ta.value.trim(); if (!text) return;
    notes = [...notes, { t: vid ? vid.currentTime : 0, text }].sort((a, b) => a.t - b.t); ta.value = ""; save();
  });
  document.getElementById("clearnotes").addEventListener("click", () => { if (notes.length && confirm("Remove all notes?")) { notes = []; save(); } });
  renderNotes();

  /* tabs */
  const body = document.getElementById("tabbody");
  const tabs = {
    Plan: () => planTab(d, folder),
    Cut: () => edl ? `<table><tr><th>#</th><th>beat</th><th>source</th><th>in → out</th><th>len</th><th>quote / reason</th></tr>${beats.map((b, i) => `<tr><td class="mono">${i + 1}</td><td>${esc(b.beat)}</td><td class="mono">${esc(b.source)}</td><td class="mono">${(+b.start).toFixed(2)} → ${(+b.end).toFixed(2)}</td><td class="mono">${(b.e - b.s).toFixed(2)}s</td><td><div>${esc(b.quote || "")}</div><div class="muted">${esc(b.reason || "")}</div></td></tr>`).join("")}</table><div class="row" style="margin-top:12px"><span class="stat"><b>${fmt(dur)}</b><span>total</span></span><span class="stat"><b>${beats.length}</b><span>ranges</span></span><span class="stat"><b>${esc(edl.grade || "—")}</b><span>grade</span></span><span class="stat"><b>${esc(edl.profile || "—")}</b><span>profile</span></span></div>` : `<div class="empty">No EDL yet.</div>`,
    Scenes: () => scenes ? `<table><tr><th>id</th><th>start → end</th><th>layout</th><th>graphic</th></tr>${stretches.map((s) => `<tr><td class="mono">${esc(s.id)}</td><td class="mono">${fmt(s.start)} → ${fmt(s.end)}</td><td>${esc(s.layout)}</td><td>${s.graphic ? `<b>${esc(s.graphic.slot)}</b> · ${esc(s.graphic.card || "")}<br><span class="muted">payoff “${esc(s.graphic.payoff_word)}” @ ${fmt(s.graphic.payoff_t)} · enter ${fmt(s.graphic.enter_t)} · exit ${fmt(s.graphic.exit_t)}</span><br>${esc(s.graphic.brief || "")}` : "—"}</td></tr>`).join("")}</table>` : `<div class="empty">No scenes.json yet.</div>`,
    Sound: () => d.sound ? `${d.sound_report && d.sound_report.final ? `<div class="row" style="margin-bottom:12px"><span class="stat"><b>${d.sound_report.final.integrated_lufs ?? "—"}</b><span>LUFS</span></span><span class="stat"><b>${d.sound_report.final.true_peak_dbtp ?? "—"}</b><span>dBTP</span></span>${d.sound_report.music && d.sound_report.music.bed_under_speech_db != null ? `<span class="stat"><b>${d.sound_report.music.bed_under_speech_db} dB</b><span>music under speech</span></span>` : ""}</div>` : ""}<table><tr><th>effect</th><th>contact</th><th>event</th><th>file</th></tr>${sfx.map((f) => `<tr><td>${esc(f.effect)}</td><td class="mono">${fmt(f.contact_s)}</td><td>${esc(f.event || "")}</td><td class="mono muted">${esc(f.file)}</td></tr>`).join("")}</table>${d.sound.music ? `<p class="muted">music: <code>${esc(d.sound.music.file)}</code> at ${d.sound.music.gain_db} dB</p>` : ""}${d.sound_report && d.sound_report.sections && d.sound_report.sections.length ? `<h3>Sections</h3><table><tr><th>name</th><th>range</th><th>LUFS</th><th>TP</th></tr>${d.sound_report.sections.map((s) => `<tr><td>${esc(s.name)}</td><td class="mono">${fmt(s.start)}–${fmt(s.end)}</td><td class="mono">${s.integrated_lufs ?? "—"}</td><td class="mono">${s.true_peak_dbtp ?? "—"}</td></tr>`).join("")}</table>` : ""}` : `<div class="empty">No sound.json yet.</div>`,
    Captions: () => d.captions.length ? `<table><tr><th>start</th><th>end</th><th>cue (highlighted word in yellow)</th></tr>${d.captions.map((c) => `<tr><td class="mono">${fmt(c.start)}</td><td class="mono">${fmt(c.end)}</td><td>${c.text.split(" ").map((w, i) => (i === c.hl ? `<b style="color:var(--accent)">${esc(w)}</b>` : esc(w))).join(" ")}</td></tr>`).join("")}</table>` : `<div class="empty">No master.ass yet.</div>`,
    Animations: () => d.animations.length ? d.animations.map((a) => `<div class="anim">${a.landing ? `<img src="${a.landing}" alt="landing frame">` : `<div></div>`}<div><b>${esc(a.slot)}</b>${a.render ? ` · <a href="${a.render}" target="_blank" style="color:var(--accent-2)">open render</a>` : ""}<details><summary>reasoning</summary><pre>${esc(a.reasoning)}</pre></details></div></div>`).join("") : `<div class="empty">No animation slots yet.</div>`,
    Critic: () => d.critic ? `<pre>${esc(d.critic)}</pre>` : `<div class="empty">No critic report yet.</div>`,
    Numbers: () => numbersTab(d),
    Transcript: () => d.takes_packed ? `<pre>${esc(d.takes_packed)}</pre>` : `<div class="empty">Not transcribed yet.</div>`,
    Memory: () => d.project ? `<pre>${esc(d.project)}</pre>` : `<div class="empty">No project.md yet (written at the end of the first session).</div>`,
  };
  const show = (name) => { body.innerHTML = tabs[name](); document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === name)); if (name === "Plan") wirePlanTab(folder, () => video(folder)); if (name === "Numbers") wireNumbersTab(folder, () => video(folder).then(() => show("Numbers"))); };
  document.querySelectorAll("#tabs button").forEach((b) => b.addEventListener("click", () => show(b.dataset.tab)));
  show(edl ? "Cut" : "Plan");
}

/* ---------- Numbers tab (edit/metrics.json, the Postiz contract, typed by hand until an importer exists) ---------- */
const PLATFORMS = ["tiktok", "instagram", "youtube", "facebook", "linkedin", "x"];
const SNAP_FIELDS = [["views", "views"], ["reach", "reach"], ["likes", "likes"], ["comments", "comments"], ["keyword_comments", "keyword comments"], ["saves", "saves"], ["shares", "shares"], ["profile_visits", "profile visits"], ["follows", "follows"], ["avg_watch_s", "avg watch s"], ["completion_rate", "completion 0–1"]];
const latestSnapshots = (m) => { const seen = {}; [...(m.snapshots || [])].sort((a, b) => String(a.at).localeCompare(String(b.at))).forEach((s) => { seen[s.platform + (s.variant ? ":" + s.variant : "")] = s; }); return Object.entries(seen); };
function numbersTab(d) {
  const m = d.metrics || { posts: {}, snapshots: [], leads: [] };
  const latest = latestSnapshots(m);
  const leads = m.leads || [];
  const count = (k) => leads.filter((l) => l[k]).length;
  const variants = d.publish && d.publish.variants ? Object.keys(d.publish.variants) : [];
  const vsel = `<select name="variant"><option value="">—</option>${["A", "B", "C", ...variants].filter((v, i, a) => a.indexOf(v) === i).map((v) => `<option value="${v}">${v}</option>`).join("")}</select>`;
  const psel = `<select name="platform">${PLATFORMS.map((p) => `<option value="${p}">${p}</option>`).join("")}</select>`;
  return `
    <div class="row" style="margin-bottom:12px">
      <span class="stat"><b>${esc(m.cta_keyword || "—")}</b><span>keyword</span></span>
      <span class="stat"><b>${Object.keys(m.posts || {}).length}</b><span>posted</span></span>
      <span class="stat"><b>${leads.length}</b><span>leads</span></span>
      <span class="stat"><b>${count("file_sent")}</b><span>files sent</span></span>
      <span class="stat"><b>${count("call_booked")}</b><span>calls</span></span>
      <span class="stat"><b>${count("joined")}</b><span>joined</span></span>
    </div>
    ${latest.length ? `<table><tr><th>platform</th><th>views</th><th>hold</th><th>saves+shares</th><th>comments (kw)</th><th>follows</th><th>as of</th></tr>${latest.map(([k, s]) => `<tr><td class="mono">${esc(k)}</td><td class="mono">${s.views ?? "—"}</td><td class="mono">${s.completion_rate != null ? Math.round(s.completion_rate * 100) + "%" : s.avg_watch_s != null ? s.avg_watch_s + " s" : "—"}</td><td class="mono">${(s.saves || 0) + (s.shares || 0)}</td><td class="mono">${s.comments ?? "—"} (${s.keyword_comments ?? 0})</td><td class="mono">${s.follows ?? "—"}</td><td class="mono muted">${esc(String(s.at).slice(0, 16))}</td></tr>`).join("")}</table>` : `<div class="empty">No snapshots yet. ${d.publish ? "Type the first numbers below after posting." : "Say <code>publish videos/…</code> first: the publisher writes <code>edit/publish.json</code>, then you post from Postiz and type the numbers here."}</div>`}
    <div class="numbers">
      <form class="upload numform" data-kind="post"><b>Posted</b> ${psel} variant ${vsel} <input name="url" placeholder="post URL" style="min-width:260px"> <input name="id" placeholder="post id" style="width:140px"> <button type="submit">add post</button></form>
      <form class="upload numform" data-kind="snapshot"><b>Snapshot</b> ${psel} variant ${vsel} <input name="at" type="date" value="${new Date().toISOString().slice(0, 10)}">
        ${SNAP_FIELDS.map(([k, l]) => `<label>${l} <input name="${k}" type="number" step="any" min="0" style="width:84px"></label>`).join(" ")} <button type="submit">add snapshot</button></form>
      <form class="upload numform" data-kind="lead"><b>Lead</b> ${psel} variant ${vsel} via <select name="via"><option>comment</option><option>dm</option><option>link</option><option>call</option></select>
        <label><input type="checkbox" name="file_sent" checked> file sent</label> <label><input type="checkbox" name="call_booked"> call booked</label> <label><input type="checkbox" name="joined"> joined</label>
        <input name="note" placeholder="note, no names" style="min-width:220px"> <button type="submit">add lead</button></form>
    </div>
    ${leads.length ? `<details style="margin-top:10px"><summary>${leads.length} lead${leads.length === 1 ? "" : "s"}</summary><table><tr><th>at</th><th>platform</th><th>via</th><th>file</th><th>call</th><th>joined</th><th>note</th></tr>${leads.map((l) => `<tr><td class="mono muted">${esc(String(l.at).slice(0, 16))}</td><td>${esc(l.platform)}${l.variant ? " " + esc(l.variant) : ""}</td><td>${esc(l.via)}</td><td>${l.file_sent ? "✓" : "—"}</td><td>${l.call_booked ? "✓" : "—"}</td><td>${l.joined ? "✓" : "—"}</td><td>${esc(l.note || "")}</td></tr>`).join("")}</table></details>` : ""}
    <p class="muted" style="font-size:12px;margin-top:10px">Appends to <code>edit/metrics.json</code>. One snapshot per platform per day is enough; the performance agent reads the latest. No names or handles in notes.</p>`;
}
function wireNumbersTab(folder, reload) {
  document.querySelectorAll(".numform").forEach((form) => form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const row = {}; new FormData(form).forEach((v, k) => { row[k] = String(v).trim(); });
    form.querySelectorAll("input[type=checkbox]").forEach((c) => { row[c.name] = c.checked; });
    if (row.at && row.at.length === 10) row.at = row.at + "T12:00:00+00:00";
    const r = await (await fetch("/api/metrics/" + encodeURIComponent(folder), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kind: form.dataset.kind, row }) })).json();
    if (r.error) return toast(r.error);
    toast(`${form.dataset.kind} saved to edit/metrics.json`); reload();
  }));
}

/* ---------- Cards ---------- */
function cards() {
  setNav("cards");
  app.innerHTML = `<h1>Cards</h1><div class="sub">${STATE.cards.length} of 12 · patterns learned from references, rewritten in my brand · drop references into <code>cards/_inbox/</code> and say “process the inbox”${STATE.inbox.length ? ` · <b style="color:var(--accent)">${STATE.inbox.length} unprocessed drop${STATE.inbox.length === 1 ? "" : "s"}</b>` : ""}</div>
    <div class="cardsgrid">${STATE.cards.map((c, i) => `<div class="card cardx" style="animation-delay:${i * 35}ms"><div class="body">
      <div class="row"><span class="pill kind-${esc(c.kind)}">${esc(c.kind)}</span><span class="muted mono" style="font-size:11px">${esc(c.file)}</span></div>
      <div class="title" style="margin-top:8px">${esc(c.title)}</div>
      <div class="what">${esc(c.what)}</div>
      <div class="kv"><b>use when</b><span>${esc(c.use_when)}</span><b>avoid when</b><span>${esc(c.avoid_when)}</span></div>
      <details style="margin-top:8px"><summary>prompt</summary><div class="prompt open">${esc(c.prompt)}</div></details>
    </div></div>`).join("")}</div>`;
}

/* ---------- Rules / Decisions / How ---------- */
function rules() {
  setNav("rules");
  const bySection = {};
  STATE.style.forEach((r) => (bySection[r.section] = bySection[r.section] || []).push(r));
  app.innerHTML = `<h1>STYLE.md</h1><div class="sub">${STATE.style.length} rules · every agent reads these, the critic checks every line · say “learn from my reviews” to add more</div>
    ${Object.entries(bySection).map(([s, rs]) => `<div class="panel"><h3>${esc(s)}</h3>${rs.map((r) => `<div class="rule"><span>${esc(r.rule)}</span><span class="meta">${esc(r.date)} · ${esc(r.origin)}</span></div>`).join("")}</div>`).join("")}`;
}
function decisions() {
  setNav("decisions");
  app.innerHTML = `<h1>DECISIONS.md</h1><div class="sub">${STATE.decisions.length} entries, newest first</div>
    ${STATE.decisions.map((d) => `<div class="decision"><span class="d">${esc(d.date)}</span> <b>${esc(d.title)}</b><p>${md(d.body)}</p></div>`).join("")}`;
}
function how() {
  setNav("how");
  const rows = STATE.how.split("\n").filter((l) => l.startsWith("|") && !/^\|\s*-/.test(l) && !/^\|\s*#/.test(l)).map((l) => l.split("|").slice(1, -1).map((c) => c.trim()));
  const tail = STATE.how.split("\n").filter((l) => l.startsWith("Side loops")).join(" ");
  app.innerHTML = `<h1>How it works</h1><div class="sub">one video through the system</div>
    <table><tr><th>#</th><th>I say / it does</th><th>file produced</th></tr>${rows.map((r) => `<tr><td class="mono">${esc(r[0])}</td><td>${md(r[1])}</td><td class="mono muted">${md(r[2])}</td></tr>`).join("")}</table>
    <p class="muted" style="margin-top:16px">${md(tail)}</p>`;
}

/* ---------- Home: the two lanes + recent items of both ---------- */
const RECENT_N = 8;
function home() {
  setNav("home");
  const reels = STATE.videos.map((x) => ({ lane: "reel", href: "#/video/" + encodeURIComponent(x.folder), title: x.plan ? x.plan.idea : x.slug, date: x.date, status: x.status, thumb: x.thumb }));
  const mons = (STATE.montage || []).map((p) => ({ lane: "montage", href: "#/montage/" + encodeURIComponent(p.folder), title: p.name, date: p.date, status: p.status, thumb: p.thumb, extra: [p.intention, p.vibe].filter(Boolean).join(" · ") }));
  const recent = [...reels, ...mons].sort((a, b) => String(b.date).localeCompare(String(a.date))).slice(0, RECENT_N);
  const inPlanning = STATE.videos.filter((x) => ["idea", "scripted", "assets"].includes(x.status)).length;
  app.innerHTML = `
    <h1>Studio</h1><div class="sub">Two lanes. Everything is a file in this repo; the agents run from chat.</div>
    <div class="lanes">
      <div class="lane talking">
        <a class="lanehead" href="#/reels"><span class="lanepill reel">talking reel</span><b>Talking reel</b><span>idea → script → assets → record → edit. Captions, graphics, sound.</span></a>
        <div class="row lanefoot"><span class="muted">${STATE.videos.length} reels · ${inPlanning} in planning</span><a class="lanebtn" href="#/new">＋ New reel</a><a class="lanebtn ghost" href="#/reels">Open library →</a></div>
      </div>
      <div class="lane montage">
        <a class="lanehead" href="#/montage"><span class="lanepill montage">montage</span><b>Montage</b><span>my photos and clips, fast cuts on the beat, in a vibe. Silent: the sound goes on in Instagram.</span></a>
        <div class="row lanefoot"><span class="muted">${(STATE.montage || []).length} project${(STATE.montage || []).length === 1 ? "" : "s"}</span><a class="lanebtn" href="#/montage/new">＋ New montage</a><a class="lanebtn ghost" href="#/montage">All montages →</a></div>
      </div>
    </div>
    <h2>Recent</h2>
    ${recent.length ? `<div class="recent">${recent.map((r, i) => `
      <a class="card rcard" href="${r.href}" style="animation-delay:${i * 30}ms">
        <div class="rthumb" style="${r.thumb ? `background-image:url('${esc(r.thumb)}')` : ""}"></div>
        <div class="body"><div class="row"><span class="lanepill ${r.lane}">${r.lane === "reel" ? "talking reel" : "montage"}</span><span class="pill status-${esc(r.status)}">${esc(r.status)}</span><span class="muted mono" style="font-size:11px">${esc(r.date)}</span></div>
          <div class="rtitle">${esc(r.title)}</div>${r.extra ? `<div class="muted small">${esc(r.extra)}</div>` : ""}</div>
      </a>`).join("")}</div>` : `<div class="empty">Nothing yet. Start a talking reel or a montage above.</div>`}`;
}

/* ---------- router ---------- */
async function route() {
  if (!STATE) await loadState();
  const h = location.hash || "#/";
  if (h.startsWith("#/video/")) return video(decodeURIComponent(h.slice(8)));
  if (h === "#/montage" || h.startsWith("#/montage/")) return montageRoute(h);
  if (h === "#/reels") return library();
  if (h === "#/new") return newReel();
  if (h === "#/cards") return cards();
  if (h === "#/rules") return rules();
  if (h === "#/decisions") return decisions();
  if (h === "#/how") return how();
  return home();
}
window.addEventListener("hashchange", route);
document.getElementById("refresh").addEventListener("click", async () => { await loadState(); route(); toast("rescanned"); });
route();

/* Montage lane: project list, wizard, project page. Talks to /api/montage* (helpers/studio_montage.py).
   Uses app.js globals at call time: app, STATE, esc, fmt, toast, setNav, loadState. */
let MSTATE = null;
let MWIZ = null;
const M_STEPS = ["Intention", "Name", "Vibe", "Beat grid", "Words", "Create"];
const M_TEXT_HINT = { none: "no words on screen, pure music", lyric_words: "1–2 words at a time, on the beat (paste the words)", kinetic_cards: "a statement in giant words on black cards" };
const SOFT_RATIO = 0.35; // a photo below this share of the median sharpness gets a "soft" flag (display only)
const mSlug = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 40).replace(/^-+|-+$/g, "");
const mUrl = (folder, rel) => `/montage-media/${encodeURIComponent(folder)}/${rel.split("/").map(encodeURIComponent).join("/")}`;
const postJSON = async (url, body) => (await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })).json();

async function loadMontage() { MSTATE = await (await fetch("/api/montage")).json(); return MSTATE; }

async function montageRoute(h) {
  setNav("montage");
  await loadMontage();
  const rest = decodeURIComponent(h.slice("#/montage".length).replace(/^\//, ""));
  if (!rest) return montageList();
  if (rest === "new") return montageNew();
  return montageProject(rest);
}

function intentionLabel(k) { return ((MSTATE.kinds.intentions || {})[k] || {}).label || k; }
function vibeLabel(slug) { const v = (MSTATE.vibes || []).find((x) => x.slug === slug); return v ? v.label : slug; }

/* ---------- list ---------- */
function montageList() {
  const ps = MSTATE.projects || [];
  app.innerHTML = `
    <h1>Montage</h1><div class="sub">${ps.length} project${ps.length === 1 ? "" : "s"} · fast cuts from my photos and clips, on the beat, in a vibe · renders are silent, the sound goes on in Instagram</div>
    <div class="start"><a class="cta" href="#/montage/new"><b>＋ New montage</b><span>intention → name → vibe → beat grid → words → drop media</span></a>
      <div class="panel" style="margin:0"><b>Vibes</b> <span class="muted">· ${(MSTATE.vibes || []).length}/${MSTATE.kinds.vibe_cap || 8}</span><div class="row" style="margin-top:8px">${(MSTATE.vibes || []).map((v) => `<span class="pill" title="${esc(v.feel)}">${esc(v.label)}</span>`).join("")}</div><div class="muted small" style="margin-top:8px">Teach a new one in chat: <code>learn a vibe from &lt;file|url&gt; as &lt;slug&gt;</code></div></div></div>
    <div class="grid">${ps.map((p, i) => `
      <a class="card" href="#/montage/${encodeURIComponent(p.folder)}" style="animation-delay:${i * 40}ms">
        <div class="thumb mthumbcard" style="${p.thumb ? `background-image:url('${esc(p.thumb)}')` : ""}">${p.length_s ? `<span class="dur">${esc(p.length_s)} s</span>` : ""}</div>
        <div class="body"><div class="title">${esc(p.name)}</div>
          <div class="row"><span class="pill status-${esc(p.status)}">${esc(p.status)}</span><span class="pill kind-type">${esc(intentionLabel(p.intention))}</span><span class="pill kind-goal">${esc(vibeLabel(p.vibe))}</span><span class="muted">${esc(p.date)} · ${p.media_n} file${p.media_n === 1 ? "" : "s"}</span></div>
        </div></a>`).join("")}
      ${ps.length ? "" : `<div class="empty">No montages yet. Start one above.</div>`}</div>`;
}

/* ---------- wizard ---------- */
function mDefaults(intention) { return (((MSTATE.kinds.intentions || {})[intention] || {}).defaults) || {}; }

function choiceCards(name, entries, chosen) {
  return `<div class="kinds">${entries.map(([k, label, hint, extra]) => `
    <label class="kind ${k === chosen ? "on" : ""}"><input type="radio" name="${name}" value="${esc(k)}" ${k === chosen ? "checked" : ""}>
      ${extra || ""}<b>${esc(label)}</b><span>${esc(hint || "")}</span></label>`).join("")}</div>`;
}

function mWizStep(w) {
  const k = MSTATE.kinds, L = k.length_s || { min: 6, max: 60 };
  switch (w.step) {
    case 0: return `<h2>What is it for?</h2><p class="lead">The intention sets the defaults: vibe, length, words. You can change each later.</p>
      ${choiceCards("intention", Object.entries(k.intentions || {}).map(([key, v]) => [key, v.label, v.hint]), w.intention)}`;
    case 1: return `<h2>Name it</h2><p class="lead">Just for you. It becomes the folder name.</p>
      <label class="field"><span>Name <em>montage/projects/${esc(new Date().toISOString().slice(0, 10))}_<b id="mslug">${esc(mSlug(w.name) || "…")}</b>/</em></span><input name="name" value="${esc(w.name)}" placeholder="e.g. Dubai weekend" autofocus></label>`;
    case 2: return `<h2>Pick the vibe</h2><p class="lead">How it feels: cut speed, grade, punctuation. Preselected from <b>${esc(intentionLabel(w.intention))}</b>.</p>
      ${choiceCards("vibe", (MSTATE.vibes || []).map((v) => [v.slug, v.label, v.feel + (v.learned_from.length ? ` · learned from ${v.learned_from.join(", ")}` : " · not learned from a sample yet"),
        v.preview ? `<img class="vprev" src="${esc(v.preview)}" alt="">` : ""]), w.vibe)}`;
    case 3: return `<h2>Beat grid</h2><p class="lead">The cut lands on a beat grid. The sound itself goes on in Instagram, so the video stays silent.</p>
      <div class="kinds gridpick">
        <label class="kind ${w.grid === "track" ? "on" : ""}"><input type="radio" name="grid" value="track" ${w.grid === "track" ? "checked" : ""}><b>Drop a reference track</b><span>timing only, never in the video: the song you will pick in Instagram</span></label>
        <label class="kind ${w.grid === "bpm" ? "on" : ""}"><input type="radio" name="grid" value="bpm" ${w.grid === "bpm" ? "checked" : ""}><b>Type a BPM</b><span>a steady grid, first beat at 0</span></label></div>
      ${w.grid === "track" ? `<label class="field" style="margin-top:14px"><span>Track <em>mp3 · m4a · wav · aac${w.track ? ` · chosen: <b>${esc(w.track.name)}</b>` : " · you can also drop it later"}</em></span><input type="file" name="trackfile" accept=".mp3,.m4a,.wav,.aac,audio/*"></label>`
        : `<label class="field" style="margin-top:14px"><span>BPM <em>40–220</em></span><input name="bpm" type="number" min="40" max="220" step="0.1" value="${esc(w.bpm)}" style="max-width:160px"></label>`}`;
    case 4: return `<h2>Words and length</h2>
      ${choiceCards("text", (k.text_modes || []).map((m) => [m, m.replace(/_/g, " "), M_TEXT_HINT[m] || ""]), w.text)}
      ${w.text !== "none" ? `<label class="field" style="margin-top:14px"><span>${w.text === "kinetic_cards" ? "The statement" : "The words"} <em>${w.text === "kinetic_cards" ? "the line in giant words" : "paste the lyrics; the editor places them on the beat"}</em></span><textarea name="lyrics" rows="3">${esc(w.lyrics)}</textarea></label>` : ""}
      <label class="field"><span>Length <em><b id="mlen">${esc(w.length_s)}</b> s</em></span><input name="length_s" type="range" min="${L.min}" max="${L.max}" step="1" value="${esc(w.length_s)}"></label>
      <label class="field"><span>Notes for the editor <em>must-use shots, what to avoid</em></span><textarea name="notes" rows="2">${esc(w.notes)}</textarea></label>`;
    default: return `<h2>Ready</h2><div class="review">
      <div class="idea">${esc(w.name)}</div>
      <div class="row"><span class="pill kind-type">${esc(intentionLabel(w.intention))}</span><span class="pill kind-goal">${esc(vibeLabel(w.vibe))}</span><span class="pill">${esc(w.length_s)} s</span><span class="pill">${esc(String(w.text).replace(/_/g, " "))}</span><span class="pill">${w.grid === "bpm" ? `${esc(w.bpm)} BPM` : w.track ? `track: ${esc(w.track.name)}` : "track: drop later"}</span></div>
      ${w.lyrics ? `<div class="kv" style="margin-top:12px"><b>words</b><span>${esc(w.lyrics)}</span></div>` : ""}</div>
      <div class="next"><b>What happens next</b><ol><li>Create writes <code>brief.json</code> and opens the project with a big drop zone.</li><li>Drop your photos and clips (HEIC is fine).</li><li>In chat: <code>make a montage for montage/projects/…</code></li></ol></div>`;
  }
}

function montageNew() {
  if (!MWIZ) {
    const first = Object.keys(MSTATE.kinds.intentions || {})[0] || "";
    const d = mDefaults(first);
    MWIZ = { step: 0, intention: first, name: "", vibe: d.vibe || "", length_s: d.length_s || 15, text: d.text || "none", grid: "track", bpm: "", track: null, lyrics: "", notes: "" };
  }
  const w = MWIZ;
  app.innerHTML = `<div class="wizard">
    <a class="muted" href="#/montage">← Montage</a>
    <ol class="steps" style="margin-top:10px">${M_STEPS.map((s, i) => `<li class="${i === w.step ? "on" : i < w.step ? "done" : ""}"><span>${i + 1}</span>${s}</li>`).join("")}</ol>
    <form id="mwiz" class="sheet">${mWizStep(w)}
      <div class="row wizbar"><button type="button" class="ghost" id="mback" ${w.step === 0 ? "disabled" : ""}>← Back</button><span class="muted err" id="mwizerr"></span><button class="primary" type="submit">${w.step === M_STEPS.length - 1 ? "Create montage" : "Next →"}</button></div>
    </form></div>`;
  const form = document.getElementById("mwiz"), err = document.getElementById("mwizerr");
  const collect = () => {
    new FormData(form).forEach((v, key) => { if (typeof v === "string") w[key] = v.trim(); });
    const f = form.querySelector("[name=trackfile]");
    if (f && f.files[0]) w.track = f.files[0];
  };
  form.querySelectorAll(".kind input").forEach((r) => r.addEventListener("change", () => {
    form.querySelectorAll(".kind").forEach((el) => el.classList.toggle("on", el.querySelector("input").checked));
    if (r.name === "intention") { const d = mDefaults(r.value); Object.assign(w, { intention: r.value, vibe: d.vibe || w.vibe, length_s: d.length_s || w.length_s, text: d.text || w.text }); }
    if (r.name === "grid" || r.name === "text") { collect(); montageNew(); }
  }));
  const nameEl = form.querySelector("[name=name]");
  if (nameEl) nameEl.addEventListener("input", () => { document.getElementById("mslug").textContent = mSlug(nameEl.value) || "…"; });
  const lenEl = form.querySelector("[name=length_s]");
  if (lenEl) lenEl.addEventListener("input", () => { document.getElementById("mlen").textContent = lenEl.value; });
  document.getElementById("mback").addEventListener("click", () => { collect(); w.step -= 1; montageNew(); });
  form.addEventListener("submit", async (e) => {
    e.preventDefault(); collect();
    if (w.step === 0 && !w.intention) return (err.textContent = "pick an intention");
    if (w.step === 1 && !mSlug(w.name)) return (err.textContent = "give it a name");
    if (w.step === 2 && !w.vibe) return (err.textContent = "pick a vibe");
    if (w.step === 3 && w.grid === "bpm" && !(+w.bpm >= 40 && +w.bpm <= 220)) return (err.textContent = "BPM must be 40–220");
    if (w.step < M_STEPS.length - 1) { w.step += 1; return montageNew(); }
    const body = { name: w.name, intention: w.intention, vibe: w.vibe, length_s: +w.length_s, text: w.text, lyrics: w.text === "none" ? "" : w.lyrics, notes: w.notes,
      grid: w.grid === "bpm" ? { source: "bpm", bpm: +w.bpm } : { source: "track" } };
    const r = await postJSON("/api/montage/new", body);
    if (r.error) return (err.textContent = r.error);
    if (w.track) {
      const fd = new FormData(); fd.append("files", w.track);
      const u = await (await fetch("/api/montage/media/" + encodeURIComponent(r.folder), { method: "POST", body: fd })).json();
      if (u.error) toast(`track not saved: ${u.error}`);
    }
    MWIZ = null; toast(`created montage/projects/${r.folder}`); await loadState();
    location.hash = "#/montage/" + encodeURIComponent(r.folder);
  });
}

/* ---------- project page ---------- */
function mediaFlags(d) {
  const idx = {}, tags = (d.media_tags && d.media_tags.items) || {}, drop = {};
  ((d.media_index && d.media_index.items) || []).forEach((i) => { idx[i.file] = i; });
  ((d.media_tags && d.media_tags.drop) || []).forEach((x) => { drop[x.file] = x.why || "drop"; });
  const sharp = Object.values(idx).map((i) => +i.sharpness).filter((n) => n > 0).sort((a, b) => a - b);
  const median = sharp.length ? sharp[Math.floor(sharp.length / 2)] : 0;
  return (file) => {
    const i = idx[file] || {}, t = tags[file] || {};
    return { hero: !!t.hero, tags: t.tags || [], note: t.note || (t.best ? `best at ${t.best.in_s}s: ${t.best.why || ""}` : ""), drop: drop[file] || "",
      dup: i.dup_of || "", soft: median > 0 && +i.sharpness > 0 && +i.sharpness < median * SOFT_RATIO, orientation: i.orientation || "" };
  };
}

function mediaTile(m, flags) {
  const f = flags(m.file);
  const visual = m.kind === "photo" && !/\.heic$/i.test(m.name) ? `<img src="${esc(m.url)}" loading="lazy" alt="">` : m.kind === "clip" ? `<video src="${esc(m.url)}#t=0.5" preload="metadata" muted playsinline></video><span class="play">▶</span>` : `<div class="noimg">${esc(m.name)}</div>`;
  return `<div class="mtile ${f.drop ? "dropme" : ""}" data-file="${esc(m.file)}" title="${esc(m.name)}${f.note ? "\n" + esc(f.note) : ""}">
    <div class="mvis">${visual}${f.hero ? `<span class="hero">★</span>` : ""}</div>
    <div class="mmeta"><span class="mono">${esc(m.name)}</span>
      <div class="row">${f.drop ? `<span class="flag bad" title="${esc(f.drop)}">drop</span>` : ""}${f.dup ? `<span class="flag bad" title="duplicate of ${esc(f.dup)}">dup</span>` : ""}${f.soft ? `<span class="flag warn">soft</span>` : ""}${f.tags.slice(0, 3).map((t) => `<span class="flag">${esc(t)}</span>`).join("")}</div></div></div>`;
}

function beatTimeline(d, dur) {
  const mj = d.montage, bg = d.beat_grid || {}, inS = +((mj.music || {}).in_s) || 0;
  const pct = (t) => `${(Math.max(0, Math.min(dur, t)) / dur) * 100}%`;
  const inRange = (t) => t >= 0 && t <= dur;
  const downs = new Set((bg.downbeats || []).map((t) => (+t - inS).toFixed(3)));
  const beats = (bg.beats || []).map((t) => +t - inS).filter(inRange);
  const shots = mj.shots || [];
  const fxMarks = [...shots.flatMap((s) => (s.fx || []).map((f) => ({ t: +s.start, type: f.type, label: `${s.id} ${f.type}` }))),
    ...(mj.cut_fx || []).map((c) => ({ t: +c.t, type: c.type, label: `${c.type} ${c.frames || ""}f @ ${fmt(c.t)}` }))];
  const words = mj.words || [];
  return `<div class="timeline mtl" id="tl">
    <div class="track grid"><span class="label">grid · ${bg.bpm ? esc(bg.bpm) + " bpm" : "no beat_grid.json"} · ${beats.length} beats</span>${beats.map((t) => `<i class="tick ${downs.has(t.toFixed(3)) ? "down" : ""}" style="left:${pct(t)}"></i>`).join("")}</div>
    <div class="track shots" style="margin-top:18px;height:44px"><span class="label">shots · ${shots.length}</span>${shots.map((s, i) => `<div class="seg shot k-${esc(s.kind)}" data-i="${i}" data-t="${+s.start}" style="left:${pct(+s.start)};width:${((+s.end - +s.start) / dur) * 100}%;${s.kind === "photo" && s.src ? `background-image:url('${esc(mUrl(d.folder, s.src))}')` : ""}" title="${esc(s.id)} · ${esc(s.kind)} · ${esc(s.src || (s.text ? (s.text.big || "") : ""))}\n${fmt(s.start)}–${fmt(s.end)} · ${esc(s.why || "")}"><span>${esc(s.id)}</span></div>`).join("")}</div>
    ${fxMarks.length ? `<div class="track" style="margin-top:18px;background:transparent"><span class="label">punctuation</span>${fxMarks.map((m) => `<div class="mark fx-${esc(m.type)}" data-t="${m.t}" style="left:${pct(m.t)}"><span class="tip">${esc(m.label)}</span></div>`).join("")}</div>` : ""}
    ${words.length ? `<div class="track" style="margin-top:18px"><span class="label">words · ${words.length}</span>${words.map((w) => `<div class="seg cue ${w.accent ? "hl" : ""}" data-t="${+w.start}" style="left:${pct(+w.start)};width:${Math.max(0.4, ((+w.end - +w.start) / dur) * 100)}%" title="${esc(w.text)}">${esc(w.text)}</div>`).join("")}</div>` : ""}
    <div class="track" style="margin-top:18px;background:transparent"><span class="label">notes</span><span id="notemarks"></span></div>
    <div class="playhead" id="ph" style="left:14px"></div>
    <div class="ruler"><span>0:00</span><span>${fmt(dur / 2)}</span><span>${fmt(dur)}</span></div>
  </div>`;
}

function briefPanel(d) {
  const b = d.brief || {}, g = b.grid || {}, k = MSTATE.kinds, L = k.length_s || { min: 6, max: 60 };
  return `<div class="panel"><h3>Brief</h3>
    <form id="mbrief" class="upload">
      <label>Vibe <select name="vibe">${(MSTATE.vibes || []).map((v) => `<option value="${esc(v.slug)}" ${v.slug === b.vibe ? "selected" : ""}>${esc(v.label)}</option>`).join("")}</select></label>
      <label>Length <input name="length_s" type="range" min="${L.min}" max="${L.max}" step="1" value="${esc(b.length_s)}" style="min-width:140px;vertical-align:middle"> <b id="mblen">${esc(b.length_s)}</b> s</label>
      <label>Words <select name="text">${(k.text_modes || []).map((m) => `<option value="${m}" ${m === b.text ? "selected" : ""}>${m.replace(/_/g, " ")}</option>`).join("")}</select></label>
      <label>Words / statement <textarea name="lyrics" rows="2" class="mta">${esc(b.lyrics || "")}</textarea></label>
      <label>Grid <select name="gsource"><option value="track" ${g.source === "track" ? "selected" : ""}>reference track</option><option value="bpm" ${g.source === "bpm" ? "selected" : ""}>BPM</option></select>
        <input name="bpm" type="number" min="40" max="220" step="0.1" value="${esc(g.bpm ?? "")}" placeholder="bpm" style="width:80px;min-width:0"></label>
      <div class="muted small">${g.file ? `track: <code>${esc(g.file)}</code> (timing only)` : "no track yet"} · drop an mp3/m4a/wav/aac on the media zone to set it</div>
      <label>Notes <textarea name="notes" rows="2" class="mta">${esc(b.notes || "")}</textarea></label>
      <button type="submit">Save brief</button>
    </form></div>`;
}

async function montageProject(folder) {
  app.innerHTML = `<div class="loading">Loading ${esc(folder)}…</div>`;
  const res = await fetch("/api/montage/" + encodeURIComponent(folder));
  const d = await res.json();
  if (d.error) { app.innerHTML = `<a class="muted" href="#/montage">← Montage</a><div class="empty" style="margin-top:12px">${esc(d.error)}</div>`; return; }
  const b = d.brief || {};
  const mj = d.montage && Array.isArray(d.montage.shots) ? d.montage : null;
  const dur = +((mj || {}).total_duration_s) || +b.length_s || 15;
  const src = d.final || d.preview;
  const flags = mediaFlags(d);
  let notes = (d.feedback && d.feedback.notes) || [];
  let selected = null;
  const critic = /VERDICT:\s*(PASS|FIX FIRST|FAIL)/.exec(d.critic || "");

  app.innerHTML = `
    <a class="muted" href="#/montage">← Montage</a>
    <div class="row" style="margin:8px 0 4px"><h1 style="margin:0">${esc(b.name || folder)}</h1><span class="lanepill montage">montage</span><span class="pill status-${esc(b.status)}">${esc(b.status)}</span><span class="pill kind-type">${esc(intentionLabel(b.intention))}</span><span class="pill kind-goal">${esc(vibeLabel(b.vibe))}</span>${critic ? `<span class="verdict ${critic[1].split(" ")[0]}">critic: ${critic[1]}</span>` : ""}</div>
    <div class="sub mono" style="font-size:12px">montage/projects/${esc(folder)}/ · ${d.media.length} media file${d.media.length === 1 ? "" : "s"} · ${b.length_s} s</div>
    <div class="video-layout">
      <div>
        ${src ? `<div class="player"><video id="vid" controls preload="metadata" src="${esc(src)}"></video></div>
          <div class="muted small" style="margin-top:6px">Showing <code>${d.final ? "final.mp4" : "preview.mp4"}</code>${d.final && d.preview ? ` · <a href="#" id="swapsrc" style="color:var(--accent-2)">show preview.mp4</a>` : ""} · silent on purpose: add the sound in Instagram, starting on its first beat.</div>`
          : `<div class="empty">No preview yet. ${d.next.command ? `Say <code>${esc(d.next.command)}</code> in chat.` : esc(d.next.text)}</div>`}
        ${mj ? beatTimeline(d, dur) : ""}
        <div class="panel" style="margin-top:16px"><div class="row" style="justify-content:space-between"><h3 style="margin:0">Media <span class="muted">${d.media.length}</span></h3>${d.media_index ? `<span class="muted small">indexed ${esc(String(d.media_index.updated || "").slice(0, 16))}</span>` : ""}</div>
          <div class="dropzone ${d.media.length ? "" : "big"}" id="dz"><b>Drop photos and clips here</b><span>jpg · png · webp · heic · mp4 · mov · m4v — or a reference track (mp3 · m4a · wav · aac) for the beat grid · click to pick</span>
            <input type="file" id="dzinput" multiple hidden accept="image/*,video/*,audio/*,.heic,.mov,.m4v,.mp3,.m4a,.wav,.aac"><progress value="0" max="100" hidden></progress><span class="muted dzstatus"></span></div>
          ${d.media.length ? `<div class="mgrid">${d.media.map((m) => mediaTile(m, flags)).join("")}</div>` : ""}
          ${d.music.length ? `<div class="muted small" style="margin-top:10px">reference track${d.music.length === 1 ? "" : "s"} (timing only): ${d.music.map((m) => `<code>${esc(m.file)}</code>`).join(" ")}</div>` : ""}
        </div>
        ${d.critic ? `<details class="panel"><summary>Critic report</summary><pre>${esc(d.critic)}</pre></details>` : ""}
      </div>
      <aside>
        <div class="next"><b>Next step</b><p>${esc(d.next.text)}</p>${d.next.command ? `<div class="cmd"><code>${esc(d.next.command)}</code><button class="ghost" id="copycmd">copy</button></div>` : ""}<p class="muted small">The studio only writes files; the agents run from chat.</p></div>
        <div class="panel swap" id="swap" hidden></div>
        <div class="panel notes">
          <h3>Notes for “apply my notes”</h3>
          <div class="muted small" style="margin-bottom:8px">Pause where something is wrong, write the note, add. Saved to <code>edit/feedback.json</code>.</div>
          <textarea id="notetext" placeholder="e.g. hold the watch shot longer, flash is off the beat here"></textarea>
          <div class="row" style="margin-top:8px"><button class="primary" id="addnote">Add at <span id="notet">0:00.00</span></button><button class="ghost" id="clearnotes">clear</button></div>
          <div id="notelist"></div>
        </div>
        ${briefPanel(d)}
      </aside>
    </div>`;

  const reload = () => montageProject(folder);
  const vid = document.getElementById("vid");
  const seek = (t) => { if (vid) { vid.currentTime = +t; vid.play().catch(() => {}); } };
  const now = () => (vid ? vid.currentTime : selected ? +selected.start : 0);
  const swapsrc = document.getElementById("swapsrc");
  if (swapsrc) swapsrc.addEventListener("click", (e) => { e.preventDefault(); const toPrev = vid.getAttribute("src") === d.final; vid.src = toPrev ? d.preview : d.final; swapsrc.textContent = toPrev ? "show final.mp4" : "show preview.mp4"; });
  const copy = document.getElementById("copycmd");
  if (copy) copy.addEventListener("click", () => navigator.clipboard.writeText(d.next.command).then(() => toast("copied"), () => toast("copy failed")));

  /* timeline */
  const tl = document.getElementById("tl"), ph = document.getElementById("ph");
  if (tl) {
    const inner = () => ({ left: 14, width: tl.getBoundingClientRect().width - 28 });
    tl.querySelectorAll("[data-t]").forEach((el) => el.addEventListener("click", (e) => { e.stopPropagation(); seek(el.dataset.t); if (el.dataset.i != null) selectShot(+el.dataset.i); }));
    tl.addEventListener("click", (e) => { const r = tl.getBoundingClientRect(), { left, width } = inner(); seek(Math.max(0, Math.min(dur, ((e.clientX - r.left - left) / width) * dur))); });
    const paint = (t) => { const { left, width } = inner(); ph.style.left = left + (t / dur) * width + "px"; };
    if (vid) vid.addEventListener("timeupdate", () => paint(vid.currentTime));
    paint(0);
  }
  if (vid) vid.addEventListener("timeupdate", () => { document.getElementById("notet").textContent = fmt(vid.currentTime); });

  /* swap shot */
  function selectShot(i) {
    selected = mj.shots[i];
    tl.querySelectorAll(".seg.shot").forEach((el) => el.classList.toggle("sel", +el.dataset.i === i));
    const box = document.getElementById("swap");
    const pickable = d.media.filter((m) => m.kind !== "audio" && m.file !== selected.src);
    box.hidden = false;
    box.innerHTML = `<h3>Shot ${esc(selected.id)} <span class="muted">${esc(selected.kind)} · ${fmt(selected.start)}–${fmt(selected.end)}</span></h3>
      <div class="muted small">${esc(selected.src || "")}${selected.why ? ` · ${esc(selected.why)}` : ""}</div>
      <div class="muted small" style="margin:8px 0 6px">Swap it for:</div>
      <div class="swapgrid">${pickable.map((m) => `<button class="swapitem" data-src="${esc(m.file)}" title="${esc(m.name)}">${m.kind === "photo" && !/\.heic$/i.test(m.name) ? `<img src="${esc(m.url)}" alt="">` : `<span>${esc(m.name)}</span>`}</button>`).join("") || `<span class="muted">no other media</span>`}</div>`;
    box.querySelectorAll(".swapitem").forEach((btn) => btn.addEventListener("click", () => {
      notes = [...notes, { t: +selected.start, text: `swap ${selected.id} for ${btn.dataset.src}`, shot: selected.id, src: btn.dataset.src }].sort((a, c) => a.t - c.t);
      save();
    }));
  }

  /* notes */
  const renderNotes = () => {
    document.getElementById("notelist").innerHTML = notes.length ? notes.map((n, i) => `
      <div class="note ${n.done ? "done" : ""}"><span class="t" data-t="${n.t}">${fmt(n.t)}</span><span class="text">${esc(n.text)}</span><span class="x" data-i="${i}" title="remove">✕</span></div>`).join("")
      : `<div class="muted small" style="padding-top:10px">No notes yet.</div>`;
    document.querySelectorAll("#notelist .t").forEach((el) => el.addEventListener("click", () => seek(el.dataset.t)));
    document.querySelectorAll("#notelist .x").forEach((el) => el.addEventListener("click", () => { notes = notes.filter((_, i) => i !== +el.dataset.i); save(); }));
    const nm = document.getElementById("notemarks");
    if (nm) nm.innerHTML = notes.map((n) => `<div class="mark note" data-t="${n.t}" style="left:${(Math.min(dur, n.t) / dur) * 100}%"><span class="tip">${esc(n.text)}</span></div>`).join("");
    if (nm) nm.querySelectorAll("[data-t]").forEach((el) => el.addEventListener("click", (e) => { e.stopPropagation(); seek(el.dataset.t); }));
  };
  const save = async () => {
    const r = await postJSON("/api/montage/feedback/" + encodeURIComponent(folder), { notes });
    renderNotes(); toast(r.ok ? "saved to edit/feedback.json" : r.error || "save failed");
  };
  document.getElementById("addnote").addEventListener("click", () => {
    const ta = document.getElementById("notetext"), text = ta.value.trim(); if (!text) return;
    notes = [...notes, { t: now(), text }].sort((a, c) => a.t - c.t); ta.value = ""; save();
  });
  document.getElementById("clearnotes").addEventListener("click", () => { if (notes.length && confirm("Remove all notes?")) { notes = []; save(); } });
  renderNotes();

  /* brief */
  const bf = document.getElementById("mbrief");
  const blen = bf.querySelector("[name=length_s]");
  blen.addEventListener("input", () => { document.getElementById("mblen").textContent = blen.value; });
  bf.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(bf), source = fd.get("gsource");
    const grid = source === "bpm" ? { source, bpm: +fd.get("bpm") } : { source, ...(fd.get("bpm") ? { bpm: +fd.get("bpm") } : {}) };
    const r = await postJSON("/api/montage/brief/" + encodeURIComponent(folder), { vibe: fd.get("vibe"), length_s: +fd.get("length_s"), text: fd.get("text"), lyrics: fd.get("lyrics"), notes: fd.get("notes"), grid });
    toast(r.error || "brief saved"); if (!r.error) reload();
  });

  /* drop zone */
  const dz = document.getElementById("dz"), input = document.getElementById("dzinput");
  const upload = (files) => {
    if (!files.length) return;
    const prog = dz.querySelector("progress"), st = dz.querySelector(".dzstatus"), fd = new FormData();
    files.forEach((f) => fd.append("files", f));
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/montage/media/" + encodeURIComponent(folder));
    prog.hidden = false;
    xhr.upload.onprogress = (ev) => { if (ev.lengthComputable) prog.value = Math.round((ev.loaded / ev.total) * 100); };
    xhr.onload = async () => {
      let r = {}; try { r = JSON.parse(xhr.responseText); } catch (_) { /* not json */ }
      if (xhr.status !== 200 || r.error) { st.textContent = r.error || `upload failed (${xhr.status})`; prog.hidden = true; return; }
      toast(`saved ${r.saved.length} file${r.saved.length === 1 ? "" : "s"}` + (r.skipped.length ? ` · skipped ${r.skipped.map((s) => s.file).join(", ")}` : ""));
      await loadState(); reload();
    };
    xhr.onerror = () => { st.textContent = "upload failed (network)"; prog.hidden = true; };
    st.textContent = `uploading ${files.length} file${files.length === 1 ? "" : "s"}… (${(files.reduce((a, f) => a + f.size, 0) / 1e6).toFixed(1)} MB)`;
    xhr.send(fd);
  };
  dz.addEventListener("click", (e) => { if (e.target === dz || e.target.closest("b,span:not(.dzstatus)")) input.click(); });
  input.addEventListener("change", () => upload([...input.files]));
  ["dragenter", "dragover"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add("over"); }));
  ["dragleave", "drop"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove("over"); }));
  dz.addEventListener("drop", (e) => upload([...e.dataTransfer.files]));
}

// Check by hand: firms whose job boards a program can't read (data/manual_firms.json), grouped
// by field, with the resume to send and the day each one was last checked (saved in this browser).
const CHECKED_KEY = "job-watcher-checked";
const checked = () => { try { return JSON.parse(localStorage.getItem(CHECKED_KEY) || "{}"); } catch { return {}; } };
const today = () => new Date().toLocaleDateString("en-CA");

fetch("data/manual_firms.json", { cache: "no-store" }).then(r => {
  if (!r.ok) throw new Error("data/manual_firms.json did not load");
  return r.json();
}).then(({ fields, firms }) => {
  const state = { city: "" };
  const cities = ["", ...MY_CITIES];
  const sw = document.getElementById("city-switch");
  sw.innerHTML = cities.map(c => `<button type="button" data-city="${c}" aria-pressed="${c === ""}">${c || "All 3 cities"}</button>`).join("");
  sw.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.city = b.dataset.city;
    sw.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
    render();
  });

  function render() {
    const seen = checked();
    document.getElementById("groups").innerHTML = Object.entries(fields).map(([key, f]) => {
      const list = firms.filter(x => x.field === key && (!state.city || x.cities.includes(state.city)));
      const items = list.map(x => {
        const id = `${key}:${x.firm}`;
        const last = seen[id];
        return `<li><span></span>
          <span><a class="title" href="${esc(x.link)}" target="_blank" rel="noopener">${esc(x.firm)}</a><span class="tag">${esc(x.odds)}</span></span>
          <a class="apply" href="${esc(x.link)}" target="_blank" rel="noopener">Open</a>
          <span class="meta">${BAT}<span>${esc(x.cities.join(", "))} · look for: ${esc(x.look_for)}</span></span>
          ${x.notes ? `<span class="meta"><span>${esc(x.notes)}</span></span>` : ""}
          <span class="tombs"><button type="button" class="tomb" data-id="${esc(id)}" aria-pressed="${last === today()}">${last ? (last === today() ? "Checked today" : `Checked ${esc(fmtDay(last))}`) : "Mark checked"}</button></span></li>`;
      }).join("");
      return `<section class="panel"><h2>${esc(f.label)} <span class="n">${list.length}</span></h2>
        <p class="hint">Resume to send: ${esc(f.resume.split("/").pop().replace(".docx", ""))}</p>
        <ul class="postings">${items || `<li class="plain"><span></span><span class="muted">None in this city.</span></li>`}</ul></section>`;
    }).join("");
  }

  document.getElementById("groups").addEventListener("click", e => {
    const b = e.target.closest(".tomb");
    if (!b) return;
    const seen = checked();
    seen[b.dataset.id] = today();
    localStorage.setItem(CHECKED_KEY, JSON.stringify(seen));
    render();
  });
  render();
}).catch(showError);

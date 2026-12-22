// Today page: how many openings each of my cities has, which ones to apply to first, a few firms
// to email today, and what changed in the latest run.
const PREVIEW = 6;
const APPLY_FIRST = 8;
const EMAIL_TODAY = 5;

loadData().then(({ status, rows, lastDay }) => {
  // ---- last run ----
  const when = new Date(status.run_time);
  const runline = document.getElementById("runline");
  runline.innerHTML =
    `Last run <b>${esc(when.toLocaleString(undefined, { weekday: "long", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }))}</b>` +
    ` · watching since ${fmtDay(status.first_run_date)}`;
  runline.title = status.run_time.replace("T", " ").replace("Z", " UTC");

  // ---- the lists ----
  // my postings come first, then by employer and title
  const order = (a, b) => ((isMine(b) ? 1 : 0) - (isMine(a) ? 1 : 0))
    || a.employer.localeCompare(b.employer) || a.title.localeCompare(b.title);
  const fresh = rows.filter(r => r.first_seen === lastDay && !r.first_run).sort(order);
  const gone = rows.filter(r => r.removed_date === lastDay).sort(order);
  const inRole = list => list.filter(isMine);
  const mine = rows.filter(r => r.status === "open" && isMine(r));

  // ---- one plaque per city; each opens the Jobs page on that city ----
  document.getElementById("counts").innerHTML = MY_CITIES.map(c => {
    const here = mine.filter(r => r.cities.includes(c));
    const n = f => here.filter(r => r.field_list.includes(f)).length;
    return `<a class="count" href="browse.html?where=${encodeURIComponent(c)}"><b>${here.length}</b><span>${c}</span>
      <small>${n("banking")} IB · ${n("commercial")} commercial</small></a>`;
  }).join("");

  // ---- apply first: the best matches I have not marked yet ----
  const first = document.getElementById("first");
  const drawFirst = () => {
    const marks = Status.all();
    const list = mine.filter(r => !marks[r.posting_id])
      .sort((a, b) => matchPoints(b, lastDay) - matchPoints(a, lastDay) || b.first_seen.localeCompare(a.first_seen) || a.title.localeCompare(b.title));
    document.getElementById("first-h").innerHTML = `Apply first <span class="n">${Math.min(APPLY_FIRST, list.length)} of ${list.length}</span>`;
    first.innerHTML = list.slice(0, APPLY_FIRST).map(r => postingItem(r, {
      apply: true, status: "", note: `send the ${RESUMES[r.field_list[0]]}`,
    })).join("") || `<li class="plain"><span></span><span class="muted">You have marked every open match. New ones show up here each morning.</span></li>`;
  };
  first.addEventListener("click", e => {
    const b = e.target.closest(".tomb");
    if (!b) return;
    Status.toggle(b.dataset.id, b.dataset.status);
    Shortlist.add(b.dataset.id);
    drawFirst();
  });
  drawFirst();

  // ---- email today: a few firms a day, best odds first, skipping the ones already emailed ----
  loadFirms().then(firms => {
    const box = document.getElementById("email");
    const draw = () => {
      const log = FirmLog.all();
      const list = firms.filter(f => f.reach === "Email" && !(log[f.id] || {}).emailed);
      document.getElementById("email-h").innerHTML = `Email today <span class="n">${list.length} firms left</span>`;
      box.innerHTML = list.slice(0, EMAIL_TODAY).map(f => firmItem(f, log[f.id])).join("");
    };
    box.addEventListener("click", e => { if (FirmLog.click(e)) draw(); });
    draw();
  }).catch(() => { document.getElementById("email-panel").hidden = true; });

  const firstDay = status.days_with_success <= 1;
  const state = { mode: "role", open: { new: false, gone: false } };
  const lists = [
    { key: "new", label: "New postings", all: fresh,
      empty: firstDay ? "Nothing yet. On the first run every posting counts as already open; new ones show up from the second day." : "No new postings" },
    { key: "gone", label: "Removed postings", all: gone,
      empty: firstDay ? "Nothing yet. Removals show up from the second day of watching." : "No postings removed" },
  ];

  function render() {
    for (const L of lists) {
      const list = state.mode === "role" ? inRole(L.all) : L.all;
      const shown = state.open[L.key] ? list : list.slice(0, PREVIEW);
      document.getElementById(`${L.key}-h`).innerHTML = `${L.label} <span class="n">${list.length.toLocaleString()}</span>`;
      const where = state.mode === "role" ? " in my fields and cities" : "";
      document.getElementById(L.key).innerHTML = list.length
        ? shown.map(r => postingItem(r)).join("")
        : `<li class="plain"><span></span><span class="muted">${firstDay ? L.empty : `${L.empty}${where} in the latest run.`}</span></li>`;
      document.getElementById(L.key).classList.toggle("role-only", state.mode === "role");
      const more = document.getElementById(`${L.key}-more`);
      more.hidden = list.length <= PREVIEW;
      more.textContent = state.open[L.key] ? "Show fewer" : `Show all ${list.length.toLocaleString()}`;
    }
  }

  document.querySelectorAll(".switch button").forEach(btn => btn.addEventListener("click", () => {
    state.mode = btn.dataset.mode;
    state.open = { new: false, gone: false };
    document.querySelectorAll(".switch button").forEach(b => b.setAttribute("aria-pressed", b === btn));
    render();
  }));
  for (const L of lists) {
    document.getElementById(`${L.key}-more`).addEventListener("click", () => {
      state.open[L.key] = !state.open[L.key];
      render();
    });
  }
  render();

  // ---- job boards: one line, with the detail in a drop-down ----
  const names = Object.fromEntries(rows.map(r => [r.source, r.employer]));
  const nameOf = s => names[s.name] || s.name;
  const ok = status.sources.filter(s => s.ok);
  const failed = status.sources.filter(s => !s.ok);
  const read = ok.reduce((sum, s) => sum + s.count, 0);
  document.getElementById("src-h").innerHTML =
    `Job boards <span class="n">${ok.length} of ${status.sources.length} answered</span>`;
  document.getElementById("src-line").innerHTML = failed.length
    ? `<span class="bulb bad" aria-hidden="true"></span> ${failed.length} did not answer: <b>${failed.map(s => esc(nameOf(s))).join(", ")}</b>. ` +
      `Their postings stay open until the board answers again. The other ${ok.length} returned ${read.toLocaleString()} postings.`
    : `<span class="bulb ok" aria-hidden="true"></span> Every board answered and returned ${read.toLocaleString()} postings in total.`;
  document.getElementById("sources").innerHTML = status.sources.map(s =>
    `<li><span class="bulb ${s.ok ? "ok" : "bad"}" role="img" aria-label="${s.ok ? "answered" : "failed"}"></span>
     <span class="name">${esc(nameOf(s))}</span>
     <span class="n">${s.ok ? s.count.toLocaleString() : "failed"}</span></li>`).join("");
}).catch(showError);

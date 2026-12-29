// Firms to email: every investment bank, commercial bank and planning firm in my cities worth applying to or
// writing to (data/firms.json), with the days I emailed and checked each one (saved in this browser).
loadFirms().then(firms => {
  const $ = id => document.getElementById(id);
  const state = { city: "", field: "" };
  const wire = (id, key, options) => {
    $(id).innerHTML = options.map(([v, label]) => `<button type="button" data-v="${esc(v)}" aria-pressed="${v === ""}">${esc(label)}</button>`).join("");
    $(id).addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      state[key] = b.dataset.v;
      $(id).querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
      render();
    });
  };
  wire("city-switch", "city", [["", "All areas"], ...Object.keys(MY_AREAS).map(a => [a, a])]);
  wire("field-switch", "field", [["", "All fields"], ...Object.entries(FIELD_LABELS)]);

  const HOW = {
    Email: ["Email first", "Smaller firms that hire from their inbox. Write to an analyst, associate or advisor by name; the general inbox is the backup."],
    Apply: ["Apply, then email", "Firms with a careers page or a formal program. Apply online, then email someone on the team the same day."],
  };
  function render() {
    const log = FirmLog.all(), q = $("q").value.trim().toLowerCase();
    const list = firms.filter(f => (!state.city || inPlace(f.cities, state.city)) && (!state.field || f.field === state.field)
      && (!q || `${f.firm} ${f.kind} ${f.look_for} ${f.cities.join(" ")} ${f.notes}`.toLowerCase().includes(q)));
    $("groups").innerHTML = Object.entries(HOW).map(([key, [title, hint]]) => {
      const part = list.filter(f => f.reach === key);
      return `<section class="panel"><h2>${title} <span class="n">${part.length}</span></h2><p class="hint">${hint}</p>
        <ul class="postings">${part.map(f => firmItem(f, log[f.id])).join("") || `<li class="plain"><span></span><span class="muted">No firms match.</span></li>`}</ul></section>`;
    }).join("");
  }
  $("q").addEventListener("input", render);
  $("groups").addEventListener("click", e => { if (FirmLog.click(e)) render(); });
  render();
}).catch(showError);

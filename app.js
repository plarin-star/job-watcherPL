// Shared by every page: header and navigation, data loading, and small helpers.

const PAGES = [
  ["index.html", "Today"],
  ["browse.html", "Jobs"],
  ["firms.html", "Firms to email"],
  ["market.html", "Market"],
];

const BAT = `<svg class="bat" viewBox="0 0 48 26" aria-hidden="true"><path d="M24 9c1-2 1.500-4 3-6 .500 2 1.500 3 3 3.500C33 3 40 2 48 6c-4 0-6 2-7 6-2-2-4-2-6 0-1 4-5 9-11 12-6-3-10-8-11-12-2-2-4-2-6 0-1-4-3-6-7-6 8-4 15-3 18 .500 1.500-.500 2.500-1.500 3-3.500 1.500 2 2 4 3 6z"/></svg>`;

// An original scarecrow for the header: crooked on its pole, with a pumpkin lantern and a holly wreath.
const SCARECROW = `<svg class="scarecrow" viewBox="0 0 200 300" aria-hidden="true">
  <defs><radialGradient id="glow"><stop offset="0" stop-color="#ffd76a" stop-opacity=".75"/><stop offset="1" stop-color="#ffd76a" stop-opacity="0"/></radialGradient></defs>
  <g transform="rotate(-6 100 290)">
    <path d="M100 300V96" stroke="#2e2118" stroke-width="8" stroke-linecap="round"/>
    <path d="M26 124L174 108" stroke="#2e2118" stroke-width="7" stroke-linecap="round"/>
    <g stroke="#d8c370" stroke-width="2.2" stroke-linecap="round">
      <path d="M30 122l-14-7M29 127l-16 1M30 132l-13 8M171 106l13-9M172 111l16-2M172 116l14 6"/>
      <path d="M72 214l-4 14M82 208l-1 15M96 218l-2 14M110 216l3 14M124 206l3 15M134 212l5 13"/>
      <path d="M90 100l-6 8M100 102v9M110 100l6 8"/>
    </g>
    <path d="M70 116L132 110 142 214 122 204 104 222 88 206 62 218z" fill="#2f4a47"/>
    <path d="M70 116L28 121 27 137 72 141zM132 110L172 105 175 121 134 136z" fill="#263c3a"/>
    <path d="M80 150l22-3 3 22-22 3z" fill="#5b3a7a"/><path d="M112 176l18-4 4 18-18 4z" fill="#7a5a2a"/>
    <path d="M80 150l22-3 3 22-22 3zM112 176l18-4 4 18-18 4zM101 114l3 104" fill="none" stroke="#f5f2cb" stroke-width="1.4" stroke-dasharray="4 3"/>
    <circle cx="103" cy="132" r="3" fill="#f5f2cb"/><circle cx="104" cy="196" r="3" fill="#f5f2cb"/>
    <path d="M78 76c0-17 10-27 23-27s23 10 23 27-9 28-23 28-23-11-23-28z" fill="#c9b98a"/>
    <path d="M84 98c6 5 28 5 34 0l3 8c-10 5-30 5-40 0z" fill="#8b7a4e"/>
    <circle cx="91" cy="74" r="5.500" fill="#2f4a47"/><circle cx="111" cy="72" r="4" fill="#5b3a7a"/>
    <path d="M89 72l4 4M93 72l-4 4M109.500 70.500l3 3M112.500 70.500l-3 3" stroke="#f5f2cb" stroke-width="1"/>
    <path d="M100 78l5 8h-9z" fill="#e08a2c"/>
    <path d="M90 91l5-3 4 4 5-4 4 3 4-3" fill="none" stroke="#4a3b22" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <ellipse cx="100" cy="55" rx="38" ry="7.500" fill="#1b1d28"/>
    <path d="M76 55C84 26 100 8 128 4c-10 14-8 32-4 51z" fill="#241a33"/>
    <path d="M77 51c14 5 32 5 46 0l1 6c-15 5-33 5-48 0z" fill="#e0485a"/>
    <path d="M30 136v34" stroke="#d8c370" stroke-width="1.500"/>
    <circle cx="30" cy="196" r="44" fill="url(#glow)"/>
    <path d="M27 172c1-5 5-7 8-6-2 2-2 4-2 7z" fill="#3f7a55"/>
    <ellipse cx="30" cy="196" rx="22" ry="19" fill="#e08a2c"/>
    <path d="M30 177c-9 6-9 32 0 38M30 177c9 6 9 32 0 38M18 181c-7 8-7 22 0 30M42 181c7 8 7 22 0 30" fill="none" stroke="#b5651d" stroke-width="1.500"/>
    <path d="M19 190l6-7 5 7zM31 190l5-7 6 7zM17 199l5 4 4-4 4 4 4-4 4 4 5-4c-2 9-7 12-13 12s-11-3-13-12z" fill="#ffe9a3"/>
    <path d="M168 120v18" stroke="#d8c370" stroke-width="1.500"/>
    <circle cx="168" cy="162" r="20" fill="none" stroke="#2f6b49" stroke-width="11"/>
    <circle cx="168" cy="162" r="20" fill="none" stroke="#5fb37c" stroke-width="4" stroke-dasharray="3 6"/>
    <g fill="#e0485a"><circle cx="152" cy="150" r="2.800"/><circle cx="186" cy="156" r="2.800"/><circle cx="158" cy="179" r="2.800"/><circle cx="181" cy="176" r="2.800"/><circle cx="168" cy="141" r="2.800"/>
      <path d="M168 181l-11-6v13zM168 181l11-6v13zM165 183l-3 12 6-4 6 4-3-12z"/></g>
  </g></svg>`;

// The header scenery, drawn as SVG on layers behind the header image.
// scene(): a huge pale mottled moon with a bare-tree bluff in front of it.
function scene() {
  return `<svg class="scene" viewBox="0 0 600 300" aria-hidden="true">
    <defs>
      <radialGradient id="halo"><stop offset="0.55" stop-color="#e8e2cf" stop-opacity=".22"/><stop offset="1" stop-color="#e8e2cf" stop-opacity="0"/></radialGradient>
      <clipPath id="disc"><circle cx="372" cy="128" r="112"/></clipPath>
      <filter id="mottle" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="4" seed="11"/>
        <feColorMatrix values="0 0 0 0 0.42  0 0 0 0 0.40  0 0 0 0 0.33  0 0 0 1.500 -0.550"/>
      </filter>
    </defs>
    <circle cx="372" cy="128" r="190" fill="url(#halo)"/>
    <circle cx="372" cy="128" r="112" fill="#e9e4d2"/>
    <rect x="250" y="6" width="244" height="244" filter="url(#mottle)" clip-path="url(#disc)" opacity=".5"/>
    <path fill="#050506" d="M0 300C56 296 82 240 112 218c30-21 52-52 84-74 20-14 46-22 66-12 26 13 40 44 62 66 26 26 60 44 100 54 50 12 110 14 176 16v32z"/>
    <g fill="none" stroke="#050506" stroke-linecap="round" transform="translate(62 34)">
      <path stroke-width="7" d="M236 134c-2-22 2-44-4-66"/>
      <path stroke-width="4" d="M233 96c-12-8-22-10-34-22M233 84c10-10 22-12 30-28M232 70c-8-10-8-22-16-30M232 70c8-8 8-20 18-28"/>
      <path stroke-width="2.500" d="M204 78c-8-2-12-8-18-10M212 84c-2-8-8-12-10-20M256 64c8-2 12-8 20-8M220 48c-2-6-8-8-10-14M246 50c2-8 8-10 10-18"/>
    </g>
  </svg>`;
}

// rooftops(): a few leaning houses with uneven roofs, bent chimneys and tiny amber windows.
function rooftops() {
  const house = (x, w, h, lean, roof, win) => {
    const y = 104 - h, peak = y - roof;
    const windows = win.map(([dx, dy]) => `<rect x="${x + dx}" y="${y + dy}" width="4" height="6" fill="#d9873f"/>`).join("");
    return `<g transform="rotate(${lean} ${x + w / 2} 104)">
      <path d="M${x} 106V${y}L${x - 5} ${y + 2}L${x + w * 0.42} ${peak}L${x + w + 6} ${y + 4}L${x + w} ${y + 2}V106z"/>
      <path d="M${x + w * 0.66} ${y - roof * 0.2}l-2-${roof * 0.75} 4-3 5 1 1 ${roof * 0.55}z"/>
      ${windows}</g>`;
  };
  const houses = [
    house(40, 34, 30, -5, 20, [[8, 8], [22, 14]]),
    house(84, 26, 44, 4, 26, [[10, 10], [10, 26]]),
    house(128, 40, 26, -3, 16, [[8, 9], [26, 9]]),
    house(330, 30, 38, 5, 24, [[12, 12]]),
    house(372, 44, 28, -4, 18, [[10, 10], [30, 12]]),
    house(430, 24, 50, 3, 30, [[9, 12], [9, 30]]),
    house(1090, 36, 30, -5, 20, [[10, 10], [24, 12]]),
    house(1140, 28, 42, 4, 24, [[10, 12]]),
  ].join("");
  return `<svg class="rooftops" viewBox="0 0 1200 120" preserveAspectRatio="xMidYMax slice" aria-hidden="true" fill="#050506">
    ${houses}<path d="M0 120V100c140-8 260 4 400-2s280-10 430-2 250 6 370-4v28z"/></svg>`;
}

// skyline(): the dark ground in front of the header image; it merges into the page below.
function skyline() {
  return `<svg class="skyline" viewBox="0 0 1200 120" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 120V100c140-14 260 4 400-4s280-16 430-4 250 8 370-6v34z" fill="#0b0b0d"/></svg>`;
}

function renderChrome() {
  const here = location.pathname.split("/").pop() || "index.html";
  const links = PAGES.map(([href, label]) =>
    `<a href="${href}"${href === here ? ' aria-current="page"' : ""}>${label}</a>`).join("");
  const header = document.createElement("header");
  header.innerHTML = `
    <div class="masthead">
      ${scene()}
      ${rooftops()}
      <div class="masthead-inner">
        <p class="wordmark">Job Watcher</p>
        <p class="tagline">Investment banking, commercial banking and financial planning openings in Ohio, Minneapolis, Kansas, Missouri, Illinois, Arizona and the Carolinas, posted on the town notice board every morning.</p>
      </div>
         <img class="scarecrow" src="download.png" alt="">
      ${skyline()}
    </div>
    <div class="navbar"><nav class="nav" aria-label="Pages">${links}</nav></div>`;
  document.body.prepend(header);

  const snow = document.createElement("div");
  snow.className = "snow";
  snow.setAttribute("aria-hidden", "true");
  for (let i = 0; i < 26; i++) {
    const flake = document.createElement("i");
    flake.style.left = `${(i * 37) % 100}%`;
    flake.style.animationDuration = `${10 + (i % 7) * 2}s`;
    flake.style.animationDelay = `${-(i * 1.3)}s`;
    const size = 2 + (i % 3) * 2;
    flake.style.width = flake.style.height = `${size}px`;
    snow.append(flake);
  }
  document.body.prepend(snow);

  const web = document.createElement("div");
  web.innerHTML = `<svg class="web" viewBox="0 0 100 100" aria-hidden="true" fill="none" stroke="#a7abb3" stroke-width="0.8">
    <path d="M100 100L0 100M100 100L100 0M100 100L8 62M100 100L30 30M100 100L62 8"/>
    <path d="M100 78Q90 80 84 93 77 88 78 100M100 56Q82 60 70 87 56 80 56 100M100 34Q74 40 55 81 34 72 34 100M100 12Q66 20 41 75 14 64 12 100"/></svg>`;
  document.body.append(web.firstChild);

  const footer = document.createElement("footer");
  footer.innerHTML = `Built from <a href="data/history.csv">history.csv</a> and <a href="data/status.json">status.json</a>. Every number on this site is calculated in your browser.`;
  document.body.append(footer);
}

// Parse CSV text (quoted fields, commas and newlines inside quotes) into objects.
function parseCSV(text) {
  const rows = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"') {
        if (text[i + 1] === '"') { field += '"'; i++; } else quoted = false;
      } else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
    else if (c !== "\r") field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const header = rows.shift() || [];
  return rows.filter(r => r.length === header.length)
    .map(r => Object.fromEntries(header.map((h, i) => [h, r[i]])));
}

// Load both data files. The service worker answers from its saved copy when offline.
async function loadData() {
  const [statusRes, historyRes] = await Promise.all([
    fetch("data/status.json", { cache: "no-store" }),
    fetch("data/history.csv", { cache: "no-store" }),
  ]);
  if (!statusRes.ok || !historyRes.ok) throw new Error("data files did not load");
  const status = await statusRes.json();
  const rows = parseCSV(await historyRes.text());
  for (const r of rows) {
    r.in_role = r.in_role === "true";
    r.first_run = r.first_run === "true";
    r.cities = r.city.split(";").filter(c => MY_CITIES.includes(c));
    r.field_list = r.fields.split(";").filter(f => f in FIELD_LABELS);
  }
  return { status, rows, lastDay: status.run_time.slice(0, 10) };
}

const dayNumber = d => Math.round(Date.parse(d + "T00:00:00Z") / 86400000);
const daysBetween = (from, to) => dayNumber(to) - dayNumber(from);
const fmtDay = d => new Date(d + "T00:00:00Z").toLocaleDateString(undefined, { month: "short", day: "numeric", timeZone: "UTC" });
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const plural = (n, word) => `${n.toLocaleString()} ${word}${n === 1 ? "" : "s"}`;

// My cities and my fields. The pipeline tags every posting in data/history.csv: "city" holds the
// cities (of mine) its location names, and "fields" the fields its title is in (empty when the
// title is outside my search). The history still keeps every posting from everywhere.
// The cities are grouped into areas, the same ones as in watcher/cities.py.
const MY_AREAS = {
  "Ohio": ["Cleveland", "Columbus", "Cincinnati", "Dayton", "Toledo"],
  "Minneapolis": ["Minneapolis"],
  "Kansas & Missouri": ["Kansas City", "Wichita", "Topeka", "St. Louis", "Springfield, MO", "Columbia, MO"],
  "Illinois": ["Chicago", "Central Illinois"],
  "Arizona": ["Phoenix", "Tucson"],
  "The Carolinas": ["Charlotte", "Raleigh", "Greensboro", "Wilmington, NC", "Greenville", "Columbia, SC", "Charleston"],
};
const MY_CITIES = Object.values(MY_AREAS).flat();
// True when one of the cities is in the place: an area, a city, or any of mine ("").
const inPlace = (cities, place) => cities.some(c => !place || c === place || (MY_AREAS[place] || []).includes(c));
// The two cities where every student applies; strong firms are easier to reach in the others.
const CROWDED = ["Chicago", "Charlotte"];
// Each employer's tier, from watcher/sources.py: "mid" for boutique, middle-market, regional and
// small firms, "large" for the well-known national ones.
const TIER_LABELS = { mid: "Middle-market, regional & small", large: "Well-known national firms" };
const FIELD_LABELS = { banking: "Investment banking", commercial: "Commercial banking", advising: "Financial advising & planning" };
const FIELD_SHORT = { banking: "IB", commercial: "commercial", advising: "advising" };
const RESUMES = { banking: "Investment Banking resume", commercial: "Credit and Commercial Banking resume", advising: "Financial Planning resume" };

// In my search: one of my three fields, in one of my cities.
const isMine = r => r.field_list.length > 0 && r.cities.length > 0;

// Which openings to apply to first. Points for what makes a posting a good match for an MS Finance
// graduate starting in 2027; the same points rank the "Apply first" list and the "Best match" sort.
function matchPoints(r, lastDay) {
  const t = r.title.toLowerCase();
  let p = 0;
  if (r.cities.some(c => !CROWDED.includes(c))) p += r.tier === "large" ? 4 : 5;   // less crowded cities
  else if (r.tier === "mid") p += 3;                              // then smaller firms in the crowded ones
  if (/\b2027\b/.test(t)) p += 3;                                 // my graduating class
  if (daysBetween(r.first_seen, lastDay) <= 7) p += 1;            // early applications get read
  if (/\b(ii|experienced)\b/.test(t) && !/\bi\/ii\b/.test(t)) p -= 3;   // usually asks for experience
  if (/bilingual/.test(t)) p -= 3;
  if (r.field_list.includes("advising")) {
    // jobs that train new advisors and pay for the licenses, ahead of ones that expect them
    if (/program|academy|trainee|registration candidate|paraplanner|planning|associate|analyst|representative/.test(t)) p += 4;
    if (/\bregistered\b|licensed|series 7/.test(t)) p -= 3;
    return p;
  }
  if (r.field_list.includes("banking")) p += 2;
  if (/\binvestment bank(ing|er)\b|\bib\b|\bm&a\b/.test(t)) p += 2;   // the core seat
  if (/\banalysts?\b|\btrainee\b|\bprogram\b/.test(t)) p += 2;    // the entry rung
  if (/\b(associate|analyst|underwriter) i\b(?!i)/.test(t)) p += 1;
  if (/middle market|industrial|corporate bank|leveraged finance|commercial (credit|bank|real estate)/.test(t)) p += 1;
  return p;
}

// Best matches first, taking turns between the fields so that no field hides the others.
function takeTurns(list, lastDay) {
  const byPoints = [...list].sort((a, b) => matchPoints(b, lastDay) - matchPoints(a, lastDay)
    || b.first_seen.localeCompare(a.first_seen) || a.title.localeCompare(b.title));
  const lanes = Object.keys(FIELD_LABELS).map(f => byPoints.filter(r => r.field_list[0] === f));
  // one posting per employer in each lane before a second one from the same employer
  for (const [i, lane] of lanes.entries()) {
    const seen = new Map();
    lanes[i] = lane.map(r => { const n = seen.get(r.employer) || 0; seen.set(r.employer, n + 1); return [n, r]; })
      .sort((a, b) => a[0] - b[0]).map(x => x[1]);
  }
  const out = [];
  for (let i = 0; out.length < byPoints.length; i++) for (const lane of lanes) if (lane[i]) out.push(lane[i]);
  return out;
}

// The first of my cities a posting is in ("" if none).
const myCity = r => (r.cities && r.cities[0]) || "";

// Shortlist: posting ids saved in this browser.
const Shortlist = {
  key: "job-watcher-shortlist",
  all() { try { return new Set(JSON.parse(localStorage.getItem(this.key) || "[]")); } catch { return new Set(); } },
  toggle(id) {
    const s = this.all();
    s.has(id) ? s.delete(id) : s.add(id);
    try { localStorage.setItem(this.key, JSON.stringify([...s])); } catch {}
    return s.has(id);
  },
  add(id) { if (!this.all().has(id)) this.toggle(id); },
};

// Application status for shortlisted postings, saved in this browser.
const STATUSES = [["applied", "Applied"], ["interviewing", "Interviewing"], ["rejected", "Rejected"]];
const Status = {
  key: "job-watcher-status",
  all() { try { return JSON.parse(localStorage.getItem(this.key) || "{}"); } catch { return {}; } },
  toggle(id, status) {
    const m = this.all();
    if (m[id] === status) delete m[id]; else m[id] = status;
    try { localStorage.setItem(this.key, JSON.stringify(m)); } catch {}
    return m[id] || "";
  },
};

function postingItem(r, { star = false, starred = false, apply = false, note = "", status = null } = {}) {
  const starBtn = star
    ? `<button class="star" data-id="${esc(r.posting_id)}" aria-pressed="${starred}" aria-label="Save ${esc(r.title)} to shortlist" title="Save to shortlist">★</button>`
    : `<span></span>`;
  const role = r.field_list && r.field_list.length
    ? r.field_list.map(f => `<span class="tag" title="${esc(FIELD_LABELS[f] || f)}">${esc(FIELD_SHORT[f] || f)}</span>`).join("")
    : (r.in_role ? `<span class="tag">my fields</span>` : "");
  const where = r.location ? `, ${esc(r.location)}` : "";
  const tombs = status === null ? "" : `<span class="tombs" role="group" aria-label="Application status">${STATUSES.map(([key, label]) =>
    `<button type="button" class="tomb" data-id="${esc(r.posting_id)}" data-status="${key}" aria-pressed="${status === key}">${label}</button>`).join("")}</span>`;
  return `<li>${starBtn}
    <span><a class="title" href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)}</a>${role}</span>
    ${apply ? `<a class="apply" href="${esc(r.url)}" target="_blank" rel="noopener">Apply</a>` : ""}
    <span class="meta">${BAT}<span>${esc(r.employer)}${where}${note ? ` · ${note}` : ""}</span></span>${tombs}</li>`;
}

// ---- the firm list (data/firms.json), used by the Today and Firms pages ----
const FIRM_ODDS = ["Priority", "Competitive", "Reach"];
async function loadFirms() {
  const res = await fetch("data/firms.json", { cache: "no-store" });
  if (!res.ok) throw new Error("data/firms.json did not load");
  const { firms } = await res.json();
  for (const f of firms) f.id = `${f.field}:${f.firm}`;
  // best odds first; within them, take turns between cities and fields so no city hides the others
  const turn = new Map();
  for (const f of firms) {
    const k = `${f.odds}|${f.cities[0]}|${f.field}`;
    f.turn = turn.get(k) || 0;
    turn.set(k, f.turn + 1);
  }
  const best = (a, b) => FIRM_ODDS.indexOf(a.odds) - FIRM_ODDS.indexOf(b.odds) || a.turn - b.turn;
  firms.sort(best);
  turn.clear();                           // then the fields take turns
  for (const f of firms) {
    const k = `${f.odds}|${f.reach}|${f.field}`;
    f.turn = turn.get(k) || 0;
    turn.set(k, f.turn + 1);
  }
  return firms.sort(best);
}

// When I last checked and emailed each firm, saved in this browser.
const FirmLog = {
  key: "job-watcher-firms",
  all() { try { return JSON.parse(localStorage.getItem(this.key) || "{}"); } catch { return {}; } },
  click(e) {                              // a press on a Checked or Emailed button; true if handled
    const b = e.target.closest(".tomb[data-mark]");
    if (!b) return false;
    const m = this.all(), row = m[b.dataset.id] || {}, today = new Date().toLocaleDateString("en-CA");
    if (row[b.dataset.mark] === today) delete row[b.dataset.mark]; else row[b.dataset.mark] = today;
    m[b.dataset.id] = row;
    try { localStorage.setItem(this.key, JSON.stringify(m)); } catch {}
    return true;
  },
};

function firmItem(f, log = {}) {
  const mark = (key, label) => `<button type="button" class="tomb" data-mark="${key}" data-id="${esc(f.id)}" aria-pressed="${Boolean(log[key])}">${label}${log[key] ? ` ${esc(fmtDay(log[key]))}` : ""}</button>`;
  return `<li><span></span>
    <span><a class="title" href="${esc(f.link)}" target="_blank" rel="noopener">${esc(f.firm)}</a><span class="tag">${esc(f.odds)}</span></span>
    <a class="apply" href="${esc(f.link)}" target="_blank" rel="noopener">Open</a>
    <span class="meta">${BAT}<span>${esc(f.cities.join(", "))} · ${esc(FIELD_LABELS[f.field])} · ${esc(f.kind)}</span></span>
    <span class="meta"><span>${esc(f.notes)} Look for: ${esc(f.look_for)}. ${f.watched ? "Its openings show on the Jobs page." : f.reach === "Apply" ? "Check its job board by hand." : ""}${f.email ? ` General inbox: <a href="mailto:${esc(f.email)}">${esc(f.email)}</a>` : ""}</span></span>
    <span class="tombs">${mark("emailed", "Emailed")}${mark("checked", "Checked")}</span></li>`;
}

function showError(err) {
  document.querySelector("main").innerHTML =
    `<div class="panel notice"><h2>The data did not load</h2><p>Check your connection and reload the page. Once the site has loaded while online, it also opens offline with the last data it saw.</p><p class="muted">${esc(err.message)}</p></div>`;
}

renderChrome();
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});

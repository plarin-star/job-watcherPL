# Job Watcher

[![Tests](https://github.com/plarin-star/job-watcherPL/actions/workflows/tests.yml/badge.svg)](https://github.com/plarin-star/job-watcherPL/actions/workflows/tests.yml)
[![Daily run](https://github.com/plarin-star/job-watcherPL/actions/workflows/daily.yml/badge.svg)](https://github.com/plarin-star/job-watcherPL/actions/workflows/daily.yml)

My personal job watcher for **entry-level roles in Chicago, Charlotte and Atlanta** in five
fields: **middle-market and boutique investment banking, valuation advisory, Big 4 and accounting
firm deal advisory, turnaround and restructuring advisory, and commercial banking credit
programs** (private equity and private credit stay tracked too). Every day, on its own, it pulls
the open positions at 35 employers, compares them with the day before, records what is new and
what is gone, and publishes the result. Firms whose job boards a program can't read are listed on
the site's **Check by hand** page (from `data/manual_firms.json`), with the resume to send.

It started as my Financial Data Analytics course project (watching since 2026-11-10), was
retargeted for my own search in December 2026, and was narrowed to three cities and five fields
on 2026-12-17.

**Live site:** https://plarin-star.github.io/job-watcherPL/

## How it works

GitHub Actions runs the pipeline every day at 09:07 UTC, with a backup run at 15:07 UTC in case GitHub starts the first one late or skips it (the second run replaces the first, so the day counts once). Each run:

1. **Fetches** every source and saves what it returns, compressed, in
   `data/raw/<UTC date>/<source>.json.gz`. A source that fails writes no raw file and does not stop
   the run. The result of every source, success or failure, is recorded in
   `data/raw/<UTC date>/_run.json`.
2. **Builds** `data/history.csv` from the raw files alone, replaying them day by day.
3. **Writes** `data/status.json`.
4. **Commits** the raw files, the history file and the status file.
5. **Opens a GitHub Issue** titled with the date that lists the new and removed postings with
   links, and closes the previous day's issue. It is opened every day, even with no changes.

A second run on the same day replaces that day's raw files, rebuilds the history, and updates that
day's issue, so each day counts once.

## Build the history from the raw files

```
python -m watcher.build
```

This rebuilds `data/history.csv` and `data/status.json` from `data/raw/` and nothing else. Running
it again gives the same files, and a change to a rule (for example the title rule) applies to every
day of the history.

Other commands:

```
python -m watcher.fetch      # fetch every source into data/raw/<today>/
python -m watcher.issue      # open or update today's issue (needs GITHUB_TOKEN, GITHUB_REPOSITORY)
pip install -r requirements-dev.txt && python -m pytest   # run the tests
```

## Sources

28 employers, each read through the JSON API of the applicant tracking system
that hosts its job board, with no login.

| Employer | Source name | Applicant tracking system | Why it is here |
|---|---|---|---|
| AlixPartners | `alixpartners` | Greenhouse | Restructuring |
| Houlihan Lokey | `houlihanlokey` | Workday (campus board) | Restructuring, valuation, banking |
| RSM US | `rsm` | Workday | Valuation and transaction advisory |
| Deloitte | `deloitte` | SmartRecruiters | Valuation and transaction advisory |
| William Blair | `williamblair` | Greenhouse | Middle-market banking (Chicago) |
| Lincoln International | `lincolninternational` | Greenhouse | Banking, restructuring, valuations (Chicago) |
| Baird | `baird` | Workday | Middle-market banking (Chicago, Milwaukee) |
| Raymond James | `raymondjames` | Workday | Banking, including restructuring |
| KeyBanc Capital Markets | `keybank` | Workday | Middle-market banking (Cleveland) |
| Harris Williams (PNC) | `harriswilliams` | Workday (PNC's board, search term `M&A`) | Middle-market M&A (Richmond) |
| Regions | `regions` | Workday | Regional bank capital markets and corporate banking (Atlanta) |
| B. Riley Securities | `briley` | Greenhouse | Boutique banking (Los Angeles) |
| D.A. Davidson | `dadavidson` | Lever | Middle-market banking (industry groups, ECM) |
| FT Partners | `ftpartners` | Greenhouse | Fintech boutique (San Francisco) |
| PwC | `pwc` | Workday (US entry-level board) | Big 4 deal advisory |
| Ankura | `ankura` | Workday | Turnaround and restructuring |
| Portage Point Partners | `portagepoint` | Lever | Restructuring (Chicago) |
| Riveron | `riveron` | Ashby | Transaction and accounting advisory (Chicago) |
| Capstone Partners (Huntington) | `capstone` | Workday (Huntington's board, search term `Capstone`) | Middle-market M&A |
| Ally | `ally` | Workday | Corporate finance lending (Charlotte) |
| Northern Trust | `northerntrust` | Workday | Credit (Chicago) |
| Fifth Third | `fifththird` | Workday | Regional bank capital markets (Chicago, Charlotte, Atlanta) |
| M&T Bank | `mtb` | Workday | Regional bank capital markets and commercial banking (Philadelphia) |
| RBC Capital Markets | `rbccm` | Workday | Investment banking (Minneapolis, Chicago, San Francisco) |
| Barings | `barings` | Workday | Private credit (Charlotte, Chicago) |
| Audax Group | `audax` | Greenhouse | Private equity and private credit |
| BMO | `bmo` | Workday | Commercial and corporate banking (Chicago, Milwaukee) |
| Huntington | `huntington` | Workday | Credit analyst program (Columbus, Chicago, Pittsburgh) |
| PNC | `pnc` | Workday | Commercial banking (Pittsburgh) |
| U.S. Bank | `usbank` | Workday | Commercial banking (Minneapolis) |
| Truist | `truist` | Workday | Commercial banking (Charlotte) |
| Wells Fargo | `wellsfargo` | Workday | Commercial banking (Charlotte) |
| Bank of America | `bankofamerica` | Workday | Commercial banking (Charlotte) |
| Capital One | `capitalone` | Workday (search term `analyst`) | Commercial banking (Richmond) |
| JPMorgan Chase | `jpmorgan` | Oracle Recruiting Cloud | Commercial lending (Columbus, Chicago) |

**Workday.** From GitHub's servers, Workday's usual address (`tenant.wdN.myworkdayjobs.com`) started
answering HTTP 429 (too many requests) to nearly every request in December 2026, even one request at
a time. Its second address, `wdN.myworkdaysite.com`, answers normally, so the pipeline reads every
Workday board there first and falls back to the usual address. Workday boards are read one at a
time with a one-second pause between requests, and a 429 waits 20, 60 and then 120 seconds before
the source is given up for the day.

**Search term.** JPMorgan Chase's board returns more than 5,000 postings (about 7,000), and
Capital One's is over Workday's 2,000-result cap, so both are requested with the search term
**`analyst`**. Harris Williams posts on PNC's board, which is also over the cap, so it has its own
source that searches PNC's board for **`M&A`**. Every other board is requested in full.

**Tier.** Every source is tagged `mid` (middle-market and boutique banks, regional banks' capital
markets arms and advisory firms) or `large` (Deloitte, RBC, BMO, U.S. Bank, Wells Fargo, Bank of
America, Capital One, JPMorgan Chase) in `watcher/sources.py`. The Browse page opens on investment
banking at `mid` firms in my cities, and its Bank size filter shows the rest.

**Not on the list.** The boutiques and small private equity firms in my career guide (for example
Fennebresque, BlackArch, GTCR, Madison Dearborn, Wind Point, Ridgemont, LLR) have no job board a
program can read, and neither do Piper Sandler, Stifel (iCIMS), Janney, Craig-Hallum, Brown Gibbons
Lang, Capstone, Mesirow, Moelis, Evercore, Lazard, Jefferies, Guggenheim, Stephens, Stout, Northland,
Lake Street, Cleary Gull, Livingstone, DC Advisory, TM Capital, Davenport, Wedbush, Roth and
Canaccord. FTI Consulting, Huron, Kroll, Citizens, Comerica, First Citizens and Synovus did not
answer at any address tried. `tools/probe_results.json` has the latest check.

Removed sources (the 25 firms of the course version) keep their raw files in `data/raw/`; the build
only reads the sources on the current list, so their postings leave the history.

## Title rule

A posting is in my search when its title, matched on whole words and ignoring case:

1. has a role word: `analyst`, `associate`, `consultant` or `underwriter`; **and**
2. matches at least one field:
   - **restructuring**: restructuring, turnaround, distressed, bankruptcy, special situations,
     liability management, interim management
   - **banking**: investment banking, IB, investment banker, M&A, industry coverage, public finance,
     leveraged finance, private capital and placements, secondary and capital structure advisory, FIG, mergers, capital markets, ECM, DCM, corporate finance,
     financial sponsors, corporate development, capital advisory, debt advisory, capital solutions
   - **valuation**: valuation(s), financial advisory, transaction advisory, transaction services,
     due diligence, fairness opinion, purchase price allocation, transaction opinions, board advisory
   - **private equity**: private equity, buyout, growth equity, investment(s) analyst/associate
   - **credit**: credit, underwriting, underwriter, lending, loan(s), commercial banking,
     corporate banking, leveraged finance, private credit, direct lending, ABL, asset-backed finance; **and**
3. has no seniority word: `senior`, `sr`, `principal`, `lead`, `manager`, `director`,
   `vice president`, `vp`, `avp`, `head`, `chief`, `managing`, `partner`, `executive`; **and**
4. is not an internship (`intern`, `internship`, `summer`, `co-op`) and not a numbered senior level
   (the role word followed by III, IV, V, VI or 3 to 9; levels I and II count as entry); **and**
5. has no excluded word: `advisor`, `adviser`, `sales`, `insurance`, `compliance`, `fraud`,
   `crime(s)`, `sanctions`, `aml`, `kyc`, `mortgage`, `consumer lending`, `consumer banking`,
   `consumer credit`, `card`, `collections`, `servicing`, `operations`, `processor`, `software`,
   `engineer`, `developer`, `it`, `investor relations`, `wealth`, `personal`, `pwm`, `private wealth`, `controller(s)`,
   `control`, `trader`, `trading`, `data`, `reporting`, `product`, `experienced associate`, `audit`,
   `retail`.

The rule lives in `watcher/title_rule.py`. It sets two columns: `in_role` (true or false) and
`fields` (the matching fields, separated by `;`). Every posting a board returns is kept in the
history; the rule only sets these columns.

## My cities

`watcher/cities.py` matches each posting's location to my three cities and their suburbs (for
example Oak Brook for Chicago, Fort Mill for Charlotte, Alpharetta for Atlanta) and writes them to the `city` column, separated by `;`. For Workday postings listed as
"N Locations" in my fields, the fetcher reads the posting's own page to get every location, so a
posting in New York and Chicago still counts for Chicago. The site opens on my cities and can show
any one city or "Anywhere".

## Files

| File | What it does |
|---|---|
| `watcher/sources.py` | The watch list: every employer, its applicant tracking system and board address |
| `watcher/fetch.py` | Calls every source, saves the raw files, records each source's result |
| `watcher/normalize.py` | Converts each tracking system's JSON to the common columns |
| `watcher/title_rule.py` | The title rule that sets `in_role` and `fields` |
| `watcher/cities.py` | Matches each location to my three cities (the `city` column) |
| `watcher/build.py` | Builds `data/history.csv` and `data/status.json` from the raw files |
| `watcher/issue.py` | Opens or updates the day's GitHub Issue and closes the previous one |
| `watcher/__init__.py` | Marks `watcher` as a Python package |
| `data/raw/<date>/<source>.json.gz` | What each source returned on each day |
| `data/raw/<date>/_run.json` | Run time and the result of every source for that day |
| `data/history.csv` | One row per posting: fields, city, first seen, last seen, status, removed date |
| `data/status.json` | The latest run: time, counts and source results |
| `index.html`, `today.js` | Today page: last run, source status, counts, new and removed postings |
| `browse.html`, `browse.js` | Browse page: open postings with a fields switch, city, field and bank size filters, search, sort, apply links, shortlist and application status |
| `market.html`, `market.js` | Market page: seven findings calculated in the browser from the history file |
| `charts.js` | The SVG charts used on the Market page |
| `app.js` | Shared navigation bar, data loading and helpers for all three pages |
| `style.css` | One set of fonts and colors for all three pages |
| `manifest.webmanifest`, `sw.js`, `icons/` | Make the site installable and let it open offline with the last data it loaded |
| `tests/test_normalize.py` | Tests the conversion of each source type to the common columns |
| `tests/test_title_rule.py` | Tests the title rule and the field tags |
| `tests/test_cities.py` | Tests matching locations to my cities |
| `tests/test_fetch.py` | Tests Workday's second address and fallback, location look-ups, and a failed source |
| `tests/test_history.py` | Tests first-seen, last-seen, removed and reopened logic, the status file, and a failed source |
| `.github/workflows/daily.yml` | The scheduled daily run |
| `.github/workflows/tests.yml` | Runs the tests on every push |
| `.github/workflows/probe.yml`, `tools/probe_sources.py`, `tools/probe_results.json` | Manual check of which candidate job boards answer; used to choose the watch list |
| `requirements-dev.txt` | The one development dependency (pytest) |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are |

## Data columns

`data/history.csv`: `posting_id` (source and the source's own ID), `source`, `source_id`,
`employer`, `title`, `location`, `department`, `posted_date`, `url`, `in_role`, `fields`, `city`,
`tier` (`mid` or `large`), `first_run`,
`first_seen`, `last_seen`, `status` (`open` or `removed`), `removed_date`. Dates are UTC,
`YYYY-MM-DD`. A column a source does not provide is left empty.

`data/status.json`: `run_time`, `first_run_date`, `days_with_success`, `open`, `new_today`,
`removed_today`, and `sources` (a list of `name`, `ok`, `count`).

## Built with

Built with Claude Code.

# Job Watcher

[![Tests](https://github.com/plarin-star/job-watcherPL/actions/workflows/tests.yml/badge.svg)](https://github.com/plarin-star/job-watcherPL/actions/workflows/tests.yml)
[![Daily run](https://github.com/plarin-star/job-watcherPL/actions/workflows/daily.yml/badge.svg)](https://github.com/plarin-star/job-watcherPL/actions/workflows/daily.yml)

My personal job watcher for **entry-level investment banking, commercial banking and financial
advising or planning roles** in Ohio, Minneapolis, Kansas, Missouri, Illinois, Arizona and the
Carolinas. Strong firms in less crowded cities rank first. Every day, on its own, it pulls the open
positions at 78 employers, compares them with the day before, records what is new and what is
gone, and publishes the result. The site also has a list of 208 firms to email or apply to
(`data/firms.json`), whether or not a program can read their job boards.

It started as my Financial Data Analytics course project (watching since 2026-11-10), was
retargeted for my own search in December 2026, and moved to these areas and three fields on
2026-12-29.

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

78 employers, each read from the applicant tracking system that hosts its job board, with no
login. `watcher/sources.py` is the list the pipeline uses.

| Employer | Source name | Applicant tracking system | Tier |
|---|---|---|---|
| Bridgepoint Investment Banking | `bridgepoint` | Workable | mid |
| Stephens | `stephens` | UKG | mid |
| Fireclay Partners | `fireclay` | Breezy | mid |
| Piper Sandler | `pipersandler` | Workday | mid |
| Stout | `stout` | Workday | mid |
| Houlihan Lokey | `houlihanlokey` | Workday | large |
| William Blair | `williamblair` | Greenhouse | mid |
| Lincoln International | `lincolninternational` | Greenhouse | mid |
| Baird | `baird` | Workday | mid |
| Raymond James | `raymondjames` | Workday | large |
| D.A. Davidson | `dadavidson` | Lever | mid |
| Capstone Partners (Huntington) | `capstone` | Workday (search terms) | mid |
| Harris Williams (PNC) | `harriswilliams` | Workday (search terms) | mid |
| B. Riley Securities | `briley` | Greenhouse | mid |
| Deloitte | `deloitte` | SmartRecruiters | large |
| Moelis & Company | `moelis` | Workday | large |
| Lazard | `lazard` | Oracle Recruiting Cloud | large |
| Northland Securities | `northland` | Workday | mid |
| Mesirow | `mesirow` | UKG | mid |
| MarshBerry | `marshberry` | UKG | mid |
| Ziegler | `ziegler` | ADP | mid |
| FMI Capital Advisors | `fmi` | Paylocity | mid |
| Focus Partners Wealth | `focuspartners` | Workday | mid |
| Wealth Enhancement | `wealthenhancement` | Workday | mid |
| CliftonLarsonAllen | `cla` | Workday (search terms) | mid |
| Mariner | `mariner` | Ashby | mid |
| Curi Capital | `curi` | Greenhouse | mid |
| Edelman Financial Engines | `edelman` | Greenhouse | mid |
| Moneta | `moneta` | ADP | mid |
| Benjamin F. Edwards | `benjaminfedwards` | ADP | mid |
| Modern Wealth Management | `modernwealth` | ADP | mid |
| Matter Family Office | `matter` | Breezy | mid |
| Thrivent | `thrivent` | Workday | large |
| Ameriprise | `ameriprise` | Workday | large |
| Fidelity Investments | `fidelity` | Workday | large |
| Vanguard | `vanguard` | Workday | large |
| Morgan Stanley | `morganstanley` | Workday (search terms) | large |
| LPL Financial | `lpl` | Workday | large |
| USAA | `usaa` | Workday (search terms) | large |
| TIAA | `tiaa` | Workday (search terms) | large |
| Northern Trust | `northerntrust` | Workday (search terms) | large |
| Wintrust | `wintrust` | Workday | mid |
| Associated Bank | `associatedbank` | Workday | mid |
| Western Alliance Bank | `westernalliance` | Workday | mid |
| Enterprise Bank & Trust | `enterprisebank` | Workday | mid |
| WesBanco | `wesbanco` | Workday | mid |
| Midland States Bank | `midlandstates` | Workday | mid |
| Live Oak Bank | `liveoak` | Workday | mid |
| Emprise Bank | `emprise` | UKG | mid |
| Park National Bank | `parknational` | UKG | mid |
| Great Southern Bank | `greatsouthern` | ADP | mid |
| UMB Bank | `umb` | Workday | mid |
| Commerce Bank | `commerce` | Phenom | mid |
| FNBO | `fnbo` | Workday | mid |
| INTRUST Bank | `intrust` | Paylocity | mid |
| Security Bank of Kansas City | `securitybankkc` | Paylocity | mid |
| nbkc bank | `nbkc` | ADP | mid |
| Simmons Bank | `simmons` | Workday | mid |
| Sunflower Bank | `sunflower` | Paylocity | mid |
| BOK Financial | `bokf` | SuccessFactors (search terms) | mid |
| SouthState Bank | `southstate` | Phenom | mid |
| Pinnacle / Synovus | `pinnacle` | Phenom | mid |
| First Horizon | `firsthorizon` | Oracle Recruiting Cloud | mid |
| TowneBank | `townebank` | UKG | mid |
| Regions | `regions` | Workday | mid |
| Fifth Third | `fifththird` | Workday | mid |
| Huntington | `huntington` | Workday | mid |
| KeyBank | `keybank` | Workday | mid |
| Truist | `truist` | Workday | mid |
| PNC | `pnc` | Workday | large |
| RBC Capital Markets | `rbccm` | Workday | large |
| BMO | `bmo` | Workday | large |
| U.S. Bank | `usbank` | Workday | large |
| Wells Fargo | `wellsfargo` | Workday | large |
| Bank of America | `bankofamerica` | Workday | large |
| Capital One | `capitalone` | Workday (search terms) | large |
| Ally | `ally` | Workday | large |
| JPMorgan Chase | `jpmorgan` | Oracle Recruiting Cloud (search terms) | large |

**Workday.** From GitHub's servers, Workday's usual address (`tenant.wdN.myworkdayjobs.com`) started
answering HTTP 429 (too many requests) to nearly every request in December 2026, even one request at
a time. Its second address, `wdN.myworkdaysite.com`, answers normally, so the pipeline reads every
Workday board there first and falls back to the usual address. Workday boards are read one at a
time with a one-second pause between requests, and a 429 waits 20, 60 and then 120 seconds before
the source is given up for the day.

**Search term.** Boards that are too large to read in full are searched instead, with the terms in
`watcher/sources.py`: JPMorgan Chase and Capital One for `analyst`, Morgan Stanley for `wealth
management`, BOK Financial for a short list. Harris Williams posts on PNC's board (searched for
`M&A`) and Capstone Partners on Huntington's (searched for `Capstone`).

**Tier.** Every source is tagged `mid` (boutique, middle-market, regional and small firms) or
`large` (well-known national firms) in `watcher/sources.py`.

**Firms to email.** Most boutiques have no job board a program can read, or only hire through their
inbox. They are in `data/firms.json` with their cities, the role to look for, a link and a general
inbox where the firm publishes one. `watched` marks the ones the daily run also reads.

Removed sources keep their raw files in `data/raw/`; the build
only reads the sources on the current list, so their postings leave the history.

## Title rule

A posting is in my search when its title, matched on whole words and ignoring case:

1. has a role word: `analyst`, `associate`, `underwriter` or `trainee`; **and**
2. matches at least one field:
   - **banking**: investment banking, M&A, capital markets, corporate finance, industry coverage,
     financial sponsors, leveraged finance, public finance, restructuring and similar teams
   - **commercial**: commercial, corporate, middle market and business banking, commercial real
     estate, credit, underwriting, lending, asset-based lending, SBA; **and**
3. has no seniority word (`senior`, `manager`, `director`, `vice president` and so on); **and**
4. is not an internship and not a numbered senior level (III and up; I and II count as entry); **and**
5. has no excluded word (consumer, mortgage, wealth, compliance, operations, technology and similar;
   the full list is `EXCLUDE` in the file).

**advising** has its own short rule: titles such as financial advisor, financial planner,
paraplanner, associate wealth advisor, wealth planning analyst, client service associate and advisor
training programs, without senior titles, corporate "financial planning & analysis" jobs, or private
wealth advisors, who need an existing book of clients.

"Associate" alone counts for commercial banking only, because in investment banking it is the rung
above analyst. Banks' training programs count without steps 1 and 3. A bare "Analyst" is matched on
the posting's department.

The rule lives in `watcher/title_rule.py`. It sets two columns: `in_role` (true or false) and
`fields` (the matching fields, separated by `;`). Every posting a board returns is kept in the
history; the rule only sets these columns.

## My cities

`watcher/cities.py` matches each posting's location to my cities and their suburbs (for example
Beachwood for Cleveland, Overland Park for Kansas City, Scottsdale for Phoenix, Fort Mill for
Charlotte) and writes them to the `city` column, separated by `;`. It checks the state, so Columbus,
GA does not count. The site groups the cities into six areas. For Workday postings listed as
"N Locations" in my fields, the fetcher reads the posting's own page to get every location, so a
posting in New York and Columbus still counts for Columbus. The site opens on my cities and can show
any one city or "Anywhere".

## Files

| File | What it does |
|---|---|
| `watcher/sources.py` | The watch list: every employer, its applicant tracking system and board address |
| `watcher/fetch.py` | Calls every source, saves the raw files, records each source's result |
| `watcher/normalize.py` | Converts each tracking system's JSON to the common columns |
| `watcher/title_rule.py` | The title rule that sets `in_role` and `fields` |
| `watcher/cities.py` | Matches each location to my cities (the `city` column) |
| `watcher/build.py` | Builds `data/history.csv` and `data/status.json` from the raw files |
| `watcher/issue.py` | Opens or updates the day's GitHub Issue and closes the previous one |
| `watcher/__init__.py` | Marks `watcher` as a Python package |
| `data/raw/<date>/<source>.json.gz` | What each source returned on each day |
| `data/raw/<date>/_run.json` | Run time and the result of every source for that day |
| `data/history.csv` | One row per posting: fields, city, first seen, last seen, status, removed date |
| `data/status.json` | The latest run: time, counts and source results |
| `data/firms.json` | The firms to email or apply to, by city and field |
| `index.html`, `today.js` | Today page: openings by area, what to apply to first, who to email today, new and removed postings |
| `browse.html`, `browse.js` | Jobs page: open postings, best match first, with city, field and firm size filters, search, apply links, shortlist and application status |
| `firms.html`, `firms.js` | Firms to email page, with Emailed and Checked buttons saved in the browser |
| `check.html` | Sends the old "Check by hand" address to the firms page |
| `market.html`, `market.js` | Market page: seven findings calculated in the browser from the history file |
| `charts.js` | The SVG charts used on the Market page |
| `app.js` | Shared navigation bar, data loading and helpers for every page |
| `style.css` | One set of fonts and colors for every page |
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

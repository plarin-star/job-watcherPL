"""Probe candidate job boards and report which ones return JSON with no login.

Used while choosing the watch list. Each candidate has several guesses (variants);
the first one that answers with postings wins. Workday guesses run one at a time
with a pause between them, because Workday rate-limits fast callers (HTTP 429).
Writes tools/probe_results.json.

Run: python tools/probe_sources.py
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import time
import urllib.error
import urllib.request

HEADERS = {"User-Agent": "job-watcher-personal/2.0", "Accept": "application/json"}
GENERIC = ["External", "Careers", "External_Careers", "External_Career_Site", "Search", "jobs"]


def wd(tenant, nums=(1, 5), sites=(), host=None):
    sites = list(sites) + GENERIC
    return [("workday", f"{host or f'{tenant}.wd{n}.myworkdayjobs.com'}|{tenant}|{s}") for n in nums for s in sites]


def gh(*slugs):
    return [("greenhouse", s) for s in slugs]


def lever(*slugs):
    return [("lever", s) for s in slugs]


def ashby(*slugs):
    return [("ashby", s) for s in slugs]


def sr(*ids):
    return [("smartrecruiters", s) for s in ids]


def small(*slugs):
    """Small firm: try the boards that small firms use, under each slug guess."""
    return gh(*slugs) + lever(*slugs) + ashby(*slugs)


WORKDAY_PAUSE = 4.0


def wds(tenant, nums, sites):
    """Workday guesses on its second address, wdN.myworkdaysite.com, then the usual one."""
    out = []
    for n in nums:
        for site in sites:
            out.append(("workday", f"wd{n}.myworkdaysite.com|{tenant}|{site}"))
            out.append(("workday", f"{tenant}.wd{n}.myworkdayjobs.com|{tenant}|{site}"))
    return out


# Round 5 (December 2026): my three cities (Chicago, Charlotte, Atlanta) and the fields beyond
# banking: valuation advisory, Big 4 deal advisory, turnaround and restructuring advisory, and
# commercial banking credit programs. Round 4 found D.A. Davidson, FT Partners, Fifth Third and M&T.
# A Workday guess may carry a fourth part, a search term ("host|tenant|site|term").
CONTROLS = {
    "keybank": wds("keybank", [5], ["External_Career_Site"]),
}

CANDIDATES = {
    # Big 4 and large accounting firms' deal advisory practices
    "pwc": wds("pwc", [3, 1], ["US_Entry_Level_Careers", "Global_Experienced_Careers", "US_Experienced_Careers"]),
    "kpmg": wds("kpmg", [1, 5], ["KPMG_Careers", "KPMGUS", "US_Careers"]) + small("kpmg", "kpmgus"),
    "ey": wds("ey", [1, 3, 5], ["EY_Careers", "EY", "ey_careers"]) + small("ey"),
    "bdo": wds("bdo", [1, 5], ["BDO_USA", "BDOUSA", "BDO"]) + wds("bdousa", [1, 5], ["BDO_USA", "BDO"]),
    "crowe": wds("crowe", [1, 5], ["Crowe", "Crowe_Careers"]) + small("crowe"),
    "forvismazars": wds("forvismazars", [1, 5], ["FORVISMazars", "forvismazars"]) + wds("forvis", [1, 5], ["FORVIS"]),
    "cherrybekaert": wds("cherrybekaert", [1, 5], ["CherryBekaert", "CB"]) + small("cherrybekaert"),
    "plantemoran": wds("plantemoran", [1, 5], ["PlanteMoran", "Plante_Moran"]) + small("plantemoran"),
    # Turnaround and restructuring advisory
    "ankura": small("ankura", "ankuraconsulting") + wds("ankura", [1, 5], ["Ankura", "Careers"]),
    "brg": small("thinkbrg", "berkeleyresearchgroup", "brg") + wds("thinkbrg", [1, 5], ["BRG"]),
    "portagepoint": small("portagepoint", "portagepointpartners"),
    "riveron": small("riveron", "riveronconsulting") + wds("riveron", [1, 5], ["Riveron"]),
    "hilco": small("hilco", "hilcoglobal") + wds("hilco", [1, 5], ["Hilco", "HilcoGlobal"]),
    "solic": small("soliccapital", "solic"),
    "guidehouse": wds("guidehouse", [1, 5], ["External", "Guidehouse"]),
    # Valuation advisory
    "kroll": wds("kroll", [1, 5], ["Kroll", "KrollCareers", "kroll_careers"]) + small("kroll"),
    "marshallstevens": small("marshallstevens", "marshallandstevens"),
    # Commercial banking credit programs (Charlotte and Atlanta banks)
    "capstone": [("workday", "wd12.myworkdaysite.com|huntington|HNBcareers|Capstone")],
    "synovus": wds("synovus", [1, 5], ["Synovus", "SynovusCareers", "External"]),
    "firsthorizon": wds("firsthorizon", [1, 5], ["FirstHorizon", "FHN", "External"]),
    "ally": wds("ally", [1, 5], ["Ally_Careers", "Ally", "External"]),
    "firstcitizens": wds("firstcitizens", [1, 5, 12], ["FCB", "FirstCitizens", "First_Citizens", "External"]),
    "wintrust": wds("wintrust", [1, 5], ["Wintrust", "WintrustCareers", "External"]),
    "oldnational": wds("oldnational", [1, 5], ["ONB", "OldNational", "External"]),
    "pinnacle": wds("pnfp", [1, 5], ["PNFP", "Pinnacle", "External"]),
}


def get_json(url, body=None):
    headers = dict(HEADERS)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        retry = exc.headers.get("Retry-After") if exc.headers else None
        raise RuntimeError(f"HTTP {exc.code}{f' retry-after={retry}' if retry else ''}: {exc.read()[:100]!r}") from None


def probe(ats, target):
    """Return (count, sample title)."""
    if ats == "greenhouse":
        jobs = get_json(f"https://boards-api.greenhouse.io/v1/boards/{target}/jobs").get("jobs", [])
        return len(jobs), jobs[0]["title"] if jobs else ""
    if ats == "lever":
        jobs = get_json(f"https://api.lever.co/v0/postings/{target}?mode=json")
        return len(jobs), jobs[0]["text"] if jobs else ""
    if ats == "ashby":
        jobs = get_json(f"https://api.ashbyhq.com/posting-api/job-board/{target}").get("jobs", [])
        return len(jobs), jobs[0]["title"] if jobs else ""
    if ats == "smartrecruiters":
        d = get_json(f"https://api.smartrecruiters.com/v1/companies/{target}/postings?limit=1")
        c = d.get("content", [])
        return d.get("totalFound"), c[0]["name"] if c else ""
    if ats == "workday":
        host, tenant, site, *term = target.split("|")
        d = get_json(f"https://{host}/wday/cxs/{tenant}/{site}/jobs",
                     {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": term[0] if term else ""})
        p = d.get("jobPostings", [])
        return d.get("total"), " / ".join(x.get("title", "") for x in p[:5]) if term else (p[0].get("title", "") if p else "")
    raise ValueError(ats)


def probe_candidate(item, workday):
    """Try the candidate's variants of one kind (Workday or not). Returns a result or None."""
    name, variants = item
    errors = []
    for ats, target in variants:
        if (ats == "workday") != workday:
            continue
        try:
            count, sample = probe(ats, target)
            if count:
                return {"name": name, "ok": True, "ats": ats, "target": target, "count": count, "sample": sample}
            errors.append(f"{ats}:{target} -> empty")
        except Exception as exc:
            errors.append(f"{ats}:{target} -> {str(exc)[:110]}")
        finally:
            if ats == "workday":
                time.sleep(WORKDAY_PAUSE)
    return {"name": name, "ok": False, "ats": None, "target": None, "count": 0, "errors": errors}


def main():
    items = list(CONTROLS.items()) + list(CANDIDATES.items())
    with ThreadPoolExecutor(max_workers=8) as pool:
        other = dict(zip([n for n, _ in items], pool.map(lambda it: probe_candidate(it, False), items)))
    results = []
    for item in items:  # Workday: one request at a time
        name = item[0]
        r = other[name]
        if not r["ok"]:
            w = probe_candidate(item, True)
            if w["ok"]:
                r = w
            else:
                r["errors"] = w["errors"][:8] + r["errors"][:4]
        results.append(r)
        print(f"{'OK  ' if r['ok'] else 'FAIL'} {name:24} {r['ats'] or '':16} {r['count']}  "
              f"{r['target'] or (r.get('errors') or [''])[0][:100]}", flush=True)
    Path("tools/probe_results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()

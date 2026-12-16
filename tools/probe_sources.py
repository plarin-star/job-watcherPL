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


# Round 3 (December 2026): middle-market and boutique investment banks in my ten cities.
# Round 2's results kept the Workday boards that answer on myworkdaysite.com; this round
# looks for more banks. A Workday guess may carry a fourth part, a search term
# ("host|tenant|site|term"), for a bank whose postings sit inside a bigger parent board.
CONTROLS = {
    "keybank": wds("keybank", [5], ["External_Career_Site"]),
    "pnc": wds("pnc", [5], ["External"]),
}

CANDIDATES = {
    # Harris Williams (Richmond) is owned by PNC; its postings are on PNC's board, which is
    # over Workday's 2,000-result cap, so try it with a search term.
    "harriswilliams_pnc": [("workday", f"wd5.myworkdaysite.com|pnc|External|{t}")
                           for t in ("Harris Williams", "M&A Analyst", "investment banking")],
    "harriswilliams": small("harriswilliams", "harriswilliamsco"),
    "rbc": wds("rbc", [3], ["RBCGLOBAL1"]),
    "pipersandler": small("pipersandler", "pipersandlercompanies")
                    + wds("pipersandler", [5, 12, 3, 1], ["Piper_Sandler", "PSC", "Careers", "External_Careers"]),
    "janney": small("janney", "janneymontgomeryscott")
              + wds("janney", [1, 5, 12], ["Janney", "JanneyCareers", "External", "Careers"]),
    "craighallum": small("craighallum", "craig-hallum", "craighallumcapitalgroup"),
    "moelis": small("moelis", "moelisandcompany", "moeliscompany") + wds("moelis", [1, 5], ["Moelis", "External"]),
    "evercore": small("evercore") + wds("evercore", [1, 5], ["Evercore", "EvercoreCareers", "External"]),
    "lazard": small("lazard") + wds("lazard", [1, 5, 3], ["Lazard", "LazardCareers", "External"]),
    "jefferies": small("jefferies") + wds("jefferies", [1, 5], ["Jefferies", "JefferiesCareers", "External"]),
    "guggenheim": small("guggenheim", "guggenheimpartners") + wds("guggenheim", [1, 5], ["Guggenheim", "External"]),
    "capitalone": wds("capitalone", [12, 1, 5], ["Capital_One", "CapitalOne", "External"]),
    "regions": wds("regions", [5, 1], ["Regions_Careers", "Regions", "External"]),
    "fifththird": wds("fifththird", [5], ["fifththirdcareers", "FifthThird", "External_Career_Site"]),
    "citizens": wds("citizensbank", [5, 1], ["Citizens", "External", "careers"]),
    "synovus": wds("synovus", [1, 5], ["Synovus", "External", "SynovusCareers"]),
    "browngibbonslang": small("browngibbonslang", "bglco", "bgl"),
    "capstone": small("capstonepartners", "capstone"),
    "brileyfinancial": small("brileyfinancial", "briley", "brileysecurities"),
    "mesirow": small("mesirow", "mesirowfinancial"),
    "cascadia": small("cascadiacapital"),
    "houlihanlokey_exp": wds("hl", [1], ["Experienced", "Careers", "External"]),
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

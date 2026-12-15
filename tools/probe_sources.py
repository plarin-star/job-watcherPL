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
WORKDAY_PAUSE = 1.5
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


# Known-good Workday boards from the class version, tried one request each, to tell an
# IP block (every one fails with 429) from a speed limit (single requests succeed).
CONTROLS = {
    "control_baird": [("workday", "baird.wd1.myworkdayjobs.com|baird|Careers")],
    "control_houlihanlokey": [("workday", "hl.wd1.myworkdayjobs.com|hl|Campus")],
    "control_pnc": [("workday", "pnc.wd5.myworkdayjobs.com|pnc|External")],
    "control_usbank": [("workday", "usbank.wd1.myworkdayjobs.com|usbank|US_Bank_Careers")],
    "control_wellsfargo": [("workday", "wd1.myworkdaysite.com|wf|WellsFargoJobs")],
    "control_truist": [("workday", "truist.wd1.myworkdayjobs.com|truist|Careers")],
    "control_raymondjames": [("workday", "raymondjames.wd1.myworkdayjobs.com|raymondjames|RaymondJamesCareers")],
    "control_northerntrust": [("workday", "ntrs.wd1.myworkdayjobs.com|ntrs|northerntrust")],
    "control_bmo": [("workday", "bmo.wd3.myworkdayjobs.com|bmo|External")],
    "control_bankofamerica": [("workday", "ghr.wd1.myworkdayjobs.com|ghr|Lateral-US")],
    "control_keybank": [("workday", "keybank.wd5.myworkdayjobs.com|keybank|External_Career_Site")],
}

CANDIDATES = {
    # Restructuring and valuation advisory
    "alixpartners": wd("alixpartners", (1, 5, 3), ["AlixPartners", "AlixPartners_Careers", "alixpartnerscareers"])
    + small("alixpartners") + sr("AlixPartners", "AlixPartnersLLP"),
    "fti": wd("fticonsulting", (1, 5, 3), ["FTI_Careers", "FTI", "FTIConsulting", "FTI_Consulting_Careers"])
    + small("fticonsulting") + sr("FTIConsulting"),
    "huron": wd("huron", (1, 5), ["Huron", "huroncareers", "Huron_Careers"])
    + wd("huronconsultinggroup", (1, 5), ["Huron"]) + small("huronconsultinggroup", "huron") + sr("HuronConsultingGroup"),
    "ssg": small("ssgca", "ssgcapitaladvisors", "ssg"),
    "kroll": wd("kroll", (1, 5, 3), ["Kroll", "kroll_careers", "Kroll_Careers"]) + small("kroll") + sr("Kroll"),
    "stout": wd("stout", (1, 5), ["Stout", "Stout_Careers"]) + small("stout", "stoutadvisory") + sr("Stout"),
    "houlihanlokey_exp": wd("hl", (1,), ["Experienced", "HL_Experienced", "Lateral"]),
    # Middle-market and boutique investment banks
    "pipersandler": wd("pipersandler", (1, 5, 12), ["PiperSandler", "Piper_Sandler", "PiperSandlerCareers", "PSC"])
    + wd("psc", (1, 5), ["PiperSandler"]) + small("pipersandler") + sr("PiperSandler"),
    "mesirow": wd("mesirow", (1, 5), ["Mesirow", "MesirowCareers"]) + small("mesirow", "mesirowfinancial") + sr("Mesirow"),
    "bakertilly": wd("bakertilly", (1, 5), ["BakerTilly", "BakerTillyCareers", "Baker_Tilly"]) + small("bakertilly") + sr("BakerTilly"),
    "cibc": wd("cibc", (3, 1), ["search", "CIBC", "campus"]),
    "fennebresque": small("fennebresque"),
    "blackarch": small("blackarch", "blackarchpartners"),
    "craighallum": small("craighallum", "craig-hallum"),
    "northland": small("northlandsecurities", "northland"),
    "cascadia": small("cascadiacapital", "cascadia"),
    "stifel": wd("stifel", (1, 5), ["StifelCareers", "Stifel_Careers", "stifelcareers"]) + small("stifel"),
    "kpmg": wd("kpmg", (1, 5), ["KPMG_Careers", "kpmgus", "US_Careers", "KPMGUS"]) + sr("KPMG", "KPMGUS"),
    "ey": wd("eyglobal", (3, 1), ["EY_Careers", "ey"]) + sr("EY"),
    "grantthornton": wd("grantthornton", (1, 5), ["GT_Careers", "GrantThornton"]) + small("grantthornton") + sr("GrantThornton"),
    "bdo": wd("bdo", (1, 5), ["BDO", "BDOCareers"]) + small("bdo", "bdousa") + sr("BDOUSA"),
    "rsm": wd("rsm", (1, 5), ["RSMCareers", "RSM", "RSMUSCareers"]) + sr("RSMUSLLP", "RSM"),
    # Private equity and private credit
    "gtcr": small("gtcr"),
    "madisondearborn": small("madisondearborn", "mdcp"),
    "windpoint": small("windpointpartners", "windpoint"),
    "ridgemont": small("ridgemontequity", "ridgemont"),
    "llr": small("llrpartners", "llr"),
    "incline": small("inclineequity", "incline"),
    "barings": wd("barings", (1, 5), ["Barings", "BaringsCareers", "Barings_Careers"])
    + wd("massmutual", (1, 5), ["MassMutual", "Barings"]) + small("barings"),
    "golub": small("golubcapital", "golub") + wd("golubcapital", (1, 5), ["Golub"]),
    "monroe": small("monroecapital", "monroe"),
    "twinbrook": small("twinbrook", "twinbrookcapital"),
    "audax": small("audax", "audaxgroup"),
    "hps": small("hpspartners", "hps") + wd("hps", (1, 5), ["HPS"]),
    "blueowl": small("blueowl", "blueowlcapital") + wd("blueowl", (1, 5), ["BlueOwl"]),
    # Credit and commercial banking
    "huntington": wd("huntington", (1, 5, 12), ["HNBcareers", "Huntington", "HuntingtonCareers"]),
    "fifththird": wd("fifththird", (1, 5), ["53", "FifthThird", "FifthThirdCareers", "Fifth_Third"]),
    "citizens": wd("citizens", (1, 5), ["citizensbank", "Citizens", "CitizensCareers"]),
    "firstcitizens": wd("firstcitizens", (1, 5, 12), ["FirstCitizens", "FCB", "First_Citizens"]),
    "associated": wd("associatedbank", (1, 5), ["AssociatedBank"]),
    "wintrust": wd("wintrust", (1, 5), ["Wintrust", "WintrustCareers"]),
    "oldnational": wd("oldnational", (1, 5), ["OldNational", "ONB"]),
    "regions": wd("regions", (1, 5), ["Regions_Careers", "Regions"]),
    "comerica": wd("comerica", (1, 5), ["Comerica", "ComericaCareers"]),
    "keybank": [("workday", "keybank.wd5.myworkdayjobs.com|keybank|External_Career_Site")],
    "citi": [("workday", "citi.wd5.myworkdayjobs.com|citi|2")],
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
        host, tenant, site = target.split("|")
        d = get_json(f"https://{host}/wday/cxs/{tenant}/{site}/jobs",
                     {"appliedFacets": {}, "limit": 1, "offset": 0, "searchText": ""})
        p = d.get("jobPostings", [])
        return d.get("total"), p[0].get("title", "") if p else ""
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

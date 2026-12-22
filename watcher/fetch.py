"""Step 1 of the pipeline: call every source and save what it returns.

Writes data/raw/<UTC date>/<source>.json.gz for every source that answers, and
data/raw/<UTC date>/_run.json recording the result of every source (success or
failure). One source failing does not stop the run, and a failed source writes
no raw file. A second run on the same day replaces that day's files.

Run: python -m watcher.fetch
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import gzip
import json
import shutil
import time
import re
import urllib.error
import urllib.parse
import urllib.request

from .normalize import convert
from .sources import SOURCES
from .title_rule import in_role

RAW_DIR = Path("data/raw")
HEADERS = {"User-Agent": "job-watcher-personal/2.0 (github.com/plarin-star/job-watcherPL)", "Accept": "application/json"}
MAX_POSTINGS = 5000


class RateLimited(Exception):
    """HTTP 429 that did not clear after waiting."""


def get_json(url, body=None, attempts=3, rate_waits=(20, 60, 120)):
    """GET (or POST when body is given) and parse JSON.

    Other errors are retried a few times. HTTP 429 (too many requests) waits longer each
    time, honouring the server's Retry-After header when it sends one.
    """
    headers = dict(HEADERS)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    last_error, tries, waits = None, 0, list(rate_waits)
    while True:
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code == 429:
                if not waits:
                    raise RateLimited(f"HTTP 429 after {len(rate_waits)} waits: {url}") from None
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                wait = waits.pop(0)
                if retry_after and retry_after.isdigit():
                    wait = max(wait, min(int(retry_after), 300))
                time.sleep(wait)
                continue
        except Exception as exc:
            last_error = exc
        tries += 1
        if tries >= attempts:
            raise last_error
        time.sleep(2 * tries)


def get_text(url, attempts=3):
    """GET a page or feed as text, for boards that have no JSON address."""
    for tries in range(1, attempts + 1):
        try:
            req = urllib.request.Request(url, headers=dict(HEADERS, Accept="*/*"))
            with urllib.request.urlopen(req, timeout=45) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception:
            if tries == attempts:
                raise
            time.sleep(2 * tries)


def fetch_greenhouse(source):
    return get_json(f"https://boards-api.greenhouse.io/v1/boards/{source['slug']}/jobs?content=false")


def fetch_lever(source):
    return get_json(f"https://api.lever.co/v0/postings/{source['slug']}?mode=json")


def fetch_ashby(source):
    return get_json(f"https://api.ashbyhq.com/posting-api/job-board/{source['slug']}")


def fetch_smartrecruiters(source):
    """Paginated: 100 postings per request. Pages are merged into one payload."""
    content, offset, total = [], 0, None
    while True:
        page = get_json(
            f"https://api.smartrecruiters.com/v1/companies/{source['company_id']}/postings?limit=100&offset={offset}"
        )
        if total is None:
            total = page.get("totalFound", 0)
        items = page.get("content", [])
        content.extend(items)
        offset += len(items)
        if not items or offset >= total or offset >= MAX_POSTINGS:
            break
    return {"totalFound": total, "content": content}


def fetch_workable(source):
    """The public feed behind a Workable careers page: every open job in one payload."""
    return get_json(f"https://apply.workable.com/api/v1/widget/accounts/{source['slug']}")


def fetch_breezy(source):
    """Breezy's public feed: a list of every open job."""
    return get_json(f"https://{source['slug']}.breezy.hr/json")


def fetch_ultipro(source):
    """UKG (UltiPro) job boards. Paginated: 100 openings per request, merged into one payload."""
    url = (f"https://{source['host']}/{source['company']}/JobBoard/{source['board']}"
           "/JobBoardView/LoadSearchResults")
    jobs, total = [], None
    while True:
        page = get_json(url, {"opportunitySearch": {
            "Top": 100, "Skip": len(jobs), "QueryString": "", "OrderBy": [], "Filters": []}})
        if total is None:
            total = page.get("totalCount", 0)
        items = page.get("opportunities") or []
        jobs.extend(items)
        if not items or len(jobs) >= total or len(jobs) >= MAX_POSTINGS:
            break
    keep = ("Id", "Title", "JobCategoryName", "PostedDate", "Locations")
    return {"totalCount": total, "opportunities": [{k: j.get(k) for k in keep} for j in jobs]}


def fetch_adp(source):
    """ADP Workforce Now job boards. Paginated: 100 openings per request, merged."""
    url = ("https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions"
           f"?cid={source['cid']}&lang=en_US&locale=en_US&$top=100")
    jobs, seen, total = [], set(), None
    while True:
        page = get_json(f"{url}&$skip={len(jobs) + 1 if jobs else 0}")
        if total is None:
            total = (page.get("meta") or {}).get("totalNumber", 0)
        items = [j for j in page.get("jobRequisitions") or [] if j.get("itemID") not in seen]
        seen.update(j.get("itemID") for j in items)
        jobs.extend(items)
        if not items or len(jobs) >= total or len(jobs) >= MAX_POSTINGS:
            break
    keep = ("itemID", "requisitionTitle", "requisitionLocations")
    out = []
    for j in jobs:
        slim, groups = {k: j.get(k) for k in keep}, j.get("customFieldGroup") or {}
        for kind, value, code, name in (("dateFields", "dateValue", "PostingDate", "postingDate"),
                                        ("stringFields", "stringValue", "ExternalJobID", "externalJobID")):
            slim[name] = next((f.get(value) for f in groups.get(kind) or []
                               if (f.get("nameCode") or {}).get("codeValue") == code), "")
        out.append(slim)
    return {"totalNumber": total, "jobRequisitions": out}


def fetch_paylocity(source):
    """Paylocity job boards: the page itself carries every opening as JSON (window.pageData)."""
    page = get_text(f"https://recruiting.paylocity.com/recruiting/jobs/All/{source['board']}/jobs")
    start = re.search(r"window\.pageData\s*=\s*", page).end()
    data, _ = json.JSONDecoder().raw_decode(page[start:])
    keep = ("JobId", "JobTitle", "LocationName", "PublishedDate", "HiringDepartment", "JobLocation")
    return {"Jobs": [{k: j.get(k) for k in keep} for j in data.get("Jobs", [])]}


def fetch_phenom(source):
    """Phenom career sites. Paginated: 100 openings per request, merged."""
    jobs, total = [], None
    while True:
        page = get_json(f"https://{source['host']}/widgets", {
            "lang": "en_us", "deviceType": "desktop", "country": "us", "pageName": "search-results",
            "ddoKey": "refineSearch", "sortBy": "", "subsearch": "", "from": len(jobs), "jobs": True,
            "counts": True, "all_fields": ["category"], "size": 100, "clearAll": False, "jdsource": "facets",
            "isSliderEnable": False, "pageId": "page1", "siteType": "external", "keywords": "",
            "global": True, "selected_fields": {}, "locationData": {}})["refineSearch"]
        if total is None:
            total = page.get("totalHits", 0)
        items = (page.get("data") or {}).get("jobs") or []
        jobs.extend(items)
        if not items or len(jobs) >= total or len(jobs) >= MAX_POSTINGS:
            break
    keep = ("jobId", "title", "category", "postedDate", "cityState", "multi_location")
    return {"totalHits": total, "jobs": [{k: j.get(k) for k in keep} for j in jobs]}


def fetch_successfactors(source):
    """SAP SuccessFactors career sites: the site's public RSS feed, without the long descriptions.

    A feed returns its 20 newest matches, so the source's search terms are asked for one by one
    and merged.
    """
    items = {}
    for term in source["search_terms"]:
        feed = get_text(f"https://{source['host']}/services/rss/job/?locale=en_US&keywords=({urllib.parse.quote(term)})")
        for item in re.findall(r"<item>(.*?)</item>", feed, re.S):
            part = {}
            for tag in ("title", "link", "pubDate"):
                m = re.search(rf"<{tag}>(.*?)</{tag}>", item, re.S)
                part[tag] = re.sub(r"^<!\[CDATA\[|\]\]>$", "", m.group(1).strip()) if m else ""
            part["link"] = part["link"].split("?")[0]
            items[part["link"]] = part
    return {"items": [items[k] for k in sorted(items)]}


WORKDAY_PAUSE = 1.0        # seconds between Workday requests
WORKDAY_DETAIL_LIMIT = 60  # most detail lookups per source per run
MULTI_LOCATION = re.compile(r"^\d+ locations$", re.I)


def fetch_workday(source):
    """Paginated POST: 20 postings per request, one request at a time, merged into one payload.

    A board with a search term is requested with it. For postings in my search that Workday
    lists as "N Locations" (or with no location), the posting's own page is read to get every location; those go in
    the payload's "locations" map (externalPath -> list of locations), so the build can match
    them to my cities from the raw file alone.
    """
    term = source.get("search_term", "")
    # Try Workday's second address first (see sources.py), then the usual one.
    pod = re.search(r"\.(wd\d+)\.", source["host"]).group(1)
    bases = [f"https://{h}/wday/cxs/{source['tenant']}/{source['site']}"
             for h in (f"{pod}.myworkdaysite.com", source["host"])]
    base = bases[0]
    try:
        get_json(base + "/jobs", {"appliedFacets": {}, "limit": 1, "offset": 0, "searchText": term}, rate_waits=())
    except Exception:
        base = bases[1]
    time.sleep(WORKDAY_PAUSE)
    postings, offset, total = [], 0, None
    while True:
        page = get_json(base + "/jobs", {"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": term})
        if total is None:  # Workday only reports the total on the first page
            total = page.get("total", 0)
        items = page.get("jobPostings", [])
        postings.extend(items)
        offset += len(items)
        if not items or offset >= total or offset >= MAX_POSTINGS:
            break
        time.sleep(WORKDAY_PAUSE)

    locations = {}
    wanted = [p for p in postings if in_role(p.get("title"))
              and (not p.get("locationsText") or MULTI_LOCATION.match(p["locationsText"]))]
    for p in wanted[:WORKDAY_DETAIL_LIMIT]:
        time.sleep(WORKDAY_PAUSE)
        try:
            info = get_json(base + p["externalPath"], rate_waits=(20,)).get("jobPostingInfo", {})
        except Exception:
            continue  # the posting is still saved; it just keeps "N Locations"
        locs = [info.get("location")] + list(info.get("additionalLocations") or [])
        locations[p["externalPath"]] = [l for l in locs if l]
    return {"total": total, "search_term": term, "jobPostings": postings, "locations": locations}


def fetch_oracle(source):
    """Oracle Recruiting Cloud. Paginated: 100 postings per request, merged into one payload.

    A board with more than 5,000 postings is requested with the source's search term.
    """
    finder = f"findReqs;siteNumber={source['site']}"
    if source.get("search_term"):
        finder += f",keyword=%22{urllib.parse.quote(source['search_term'])}%22"
    reqs, offset, total = [], 0, None
    while True:
        page = get_json(
            f"https://{source['host']}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true"
            f"&expand=requisitionList&finder={finder},sortBy=POSTING_DATES_DESC,limit=100,offset={offset}"
        )
        item = (page.get("items") or [{}])[0]
        if total is None:
            total = item.get("TotalJobsCount", 0)
        items = item.get("requisitionList") or []
        reqs.extend(items)
        offset += len(items)
        if not items or offset >= total or offset >= MAX_POSTINGS:
            break
    return {"TotalJobsCount": total, "search_term": source.get("search_term", ""), "requisitionList": reqs}


GS_QUERY = (
    "query GetRoles($searchQueryInput: RoleSearchQueryInput!) { roleSearch(searchQueryInput: $searchQueryInput) "
    "{ totalCount items { roleId corporateTitle jobTitle jobFunction division "
    "locations { primary state country city } externalSource { sourceId } } } }"
)


def fetch_goldman(source):
    """Goldman Sachs' own careers API. Paginated: 100 roles per request, merged."""
    roles, page_number, total = [], 0, None
    while True:
        page = get_json("https://api-higher.gs.com/gateway/api/v1/graphql", {
            "operationName": "GetRoles", "query": GS_QUERY,
            "variables": {"searchQueryInput": {
                "page": {"pageSize": 100, "pageNumber": page_number},
                "sort": {"sortStrategy": "POSTED_DATE", "sortOrder": "DESC"},
                "filters": [], "experiences": ["PROFESSIONAL", "EARLY_CAREER"], "searchTerm": "",
            }},
        })
        if page.get("errors"):
            raise RuntimeError(json.dumps(page["errors"])[:200])
        result = page["data"]["roleSearch"]
        if total is None:
            total = result.get("totalCount", 0)
        items = result.get("items") or []
        roles.extend(items)
        page_number += 1
        if not items or len(roles) >= total or len(roles) >= MAX_POSTINGS:
            break
    return {"totalCount": total, "items": roles}


FETCHERS = {
    "oracle": fetch_oracle,
    "goldman": fetch_goldman,
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby,
    "smartrecruiters": fetch_smartrecruiters,
    "workday": fetch_workday,
    "workable": fetch_workable,
    "breezy": fetch_breezy,
    "ultipro": fetch_ultipro,
    "adp": fetch_adp,
    "paylocity": fetch_paylocity,
    "phenom": fetch_phenom,
    "successfactors": fetch_successfactors,
}


def write_gz(path, payload):
    """Write JSON gzip-compressed, with no timestamp so the same data gives the same file."""
    text = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    with open(path, "wb") as fh:
        with gzip.GzipFile(filename="", fileobj=fh, mode="wb", mtime=0) as gz:
            gz.write(text.encode("utf-8"))


def fetch_one(source, day_dir, day):
    """Fetch one source. Never raises: returns the result entry for _run.json."""
    try:
        raw = FETCHERS[source["ats"]](source)
        count = len(convert(raw, source, day))
        if count == 0:
            raise ValueError("board returned no postings")
        write_gz(day_dir / f"{source['name']}.json.gz", raw)
        return {"name": source["name"], "ok": True, "count": count, "error": None}
    except Exception as exc:
        return {"name": source["name"], "ok": False, "count": 0, "error": repr(exc)[:300]}


def run(sources=SOURCES, raw_dir=RAW_DIR, now=None):
    now = now or datetime.now(timezone.utc)
    day = now.date().isoformat()
    day_dir = Path(raw_dir) / day
    if day_dir.exists():  # second run on the same day replaces that day's files
        shutil.rmtree(day_dir)
    day_dir.mkdir(parents=True)

    # Workday rate-limits callers that send many requests at once, so every Workday board is
    # read one after another on a single worker, while the other systems run side by side.
    workday = [s for s in sources if s["ats"] == "workday"]
    others = [s for s in sources if s["ats"] != "workday"]
    with ThreadPoolExecutor(max_workers=6) as pool:
        wd_future = pool.submit(lambda: [fetch_one(s, day_dir, day) for s in workday])
        other_results = list(pool.map(lambda s: fetch_one(s, day_dir, day), others))
        by_name = {r["name"]: r for r in other_results + wd_future.result()}
    results = [by_name[s["name"]] for s in sources]

    run_info = {"run_time": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "date": day, "sources": results}
    (day_dir / "_run.json").write_text(json.dumps(run_info, indent=2) + "\n")
    for r in results:
        print(f"{'OK  ' if r['ok'] else 'FAIL'} {r['name']:15} {r['count']:6}  {r['error'] or ''}")
    ok = sum(r["ok"] for r in results)
    print(f"{ok}/{len(results)} sources succeeded for {day}")
    if ok == 0:
        raise SystemExit("every source failed; nothing to commit")
    return run_info


if __name__ == "__main__":
    run()

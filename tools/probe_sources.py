"""Scout round 2: which of these boards return their postings as data? (temporary branch)"""
import concurrent.futures as cf
import json
import os
import re
import sys
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36", "Accept": "application/json, text/html, */*"}


def call(url, body=None, timeout=20):
    h = dict(UA)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def workday(host, tenant, site):
    pod = re.search(r"wd\d+", host).group(0)
    err = ""
    for h in (f"{pod}.myworkdaysite.com", host):
        try:
            d = json.loads(call(f"https://{h}/wday/cxs/{tenant}/{site}/jobs", {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": "associate"}))
            return d["total"], [f"{p.get('title')} @ {p.get('locationsText')}" for p in d["jobPostings"]][:12]
        except Exception as e:
            err += f"{h}: {str(e)[:60]}; "
    raise RuntimeError(err)


def ultipro(host, code, guid):
    d = json.loads(call(f"https://{host}/{code}/JobBoard/{guid}/JobBoardView/LoadSearchResults",
                        {"opportunitySearch": {"Top": 100, "Skip": 0, "QueryString": "", "OrderBy": [], "Filters": []}}))
    return d.get("totalCount"), [json.dumps(d["opportunities"][0])[:700]] + [o["Title"] for o in d["opportunities"]][:40]


def adp(cid):
    d = json.loads(call(f"https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid={cid}&timeStamp=1&lang=en_US&locale=en_US&$top=100"))
    return d.get("meta", {}).get("totalNumber"), [json.dumps(d["jobRequisitions"][0])[:700]] + [o.get("requisitionTitle") for o in d["jobRequisitions"]][:30]


def paylocity(guid):
    t = call(f"https://recruiting.paylocity.com/recruiting/jobs/All/{guid}/x")
    d = json.loads(re.search(r"window\.pageData\s*=\s*(\{.*?\});\s*\n", t, re.S).group(1))
    return len(d["Jobs"]), [json.dumps(d["Jobs"][0])[:600]] + [o.get("JobTitle") for o in d["Jobs"]][:30]


def oracle(host, site):
    d = json.loads(call(f"https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList&finder=findReqs;siteNumber={site},sortBy=POSTING_DATES_DESC,limit=50,offset=0"))
    i = d["items"][0]
    return i["TotalJobsCount"], [f"{r['Title']} @ {r['PrimaryLocation']}" for r in i["requisitionList"]][:25]


def ashby(slug):
    d = json.loads(call(f"https://api.ashbyhq.com/posting-api/job-board/{slug}"))
    return len(d["jobs"]), [f"{j['title']} @ {j['location']}" for j in d["jobs"]][:40]


def raw(url, show=600):
    t = call(url)
    return len(t), [t[:show]]


def phenom(host):
    d = json.loads(call(f"https://{host}/widgets", {"lang": "en_us", "deviceType": "desktop", "country": "us", "pageName": "search-results", "ddoKey": "refineSearch",
        "sortBy": "", "subsearch": "", "from": 0, "jobs": True, "counts": True, "all_fields": ["category", "city"], "size": 20, "clearAll": False,
        "jdsource": "facets", "isSliderEnable": False, "pageId": "page1", "siteType": "external", "keywords": "analyst", "global": True, "selected_fields": {}, "locationData": {}}))
    r = d["refineSearch"]
    return r["totalHits"], [json.dumps(r["data"]["jobs"][0])[:700]] + [f"{j['title']} @ {j.get('cityState')}" for j in r["data"]["jobs"]]


def gh(slug):
    d = json.loads(call(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"))
    return len(d["jobs"]), [f"{j['title']} @ {j['location']['name']}" for j in d["jobs"]][:40]


def icims(host):
    t = call(f"https://{host}/jobs/search?ss=1&in_iframe=1&searchKeyword=associate&pr=0")
    i = t.find("iCIMS_JobsTable")
    return len(t), [re.sub(r"\s+", " ", t[i:i + 2500]), str(re.findall(r"Page \d+ of \d+", t)[:2])]


def links(url):
    t = call(url)
    return len(t), sorted(set(re.findall(r"https?://[^\"'<> ]*(?:job|career|recruit|greenhouse|lever|workday|icims|paylocity|ashby|talent)[^\"'<> ]*", t)))[:40]


T = json.loads(os.environ.get("TARGETS") or open("tools/targets.json").read())
if __name__ == "__main__":
    ex = cf.ThreadPoolExecutor(12)
    fs = {ex.submit(globals()[t[1]], *t[2:]): t for t in T}
    try:
        for f in cf.as_completed(fs, timeout=90):
            t = fs.pop(f)
            try:
                n, s = f.result()
                print("SCOUT " + json.dumps({"n": t[0], "count": n, "s": s}), flush=True)
            except Exception as e:
                print("SCOUT " + json.dumps({"n": t[0], "error": repr(e)[:260]}), flush=True)
    except cf.TimeoutError:
        for t in fs.values():
            print("SCOUT " + json.dumps({"n": t[0], "error": "slow"}), flush=True)
    os._exit(0)

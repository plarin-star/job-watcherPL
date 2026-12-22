"""Scout firms in my cities: is the site up, does it name my cities, and which job board does it use?

For each firm: open the home page and up to four of its careers / contact / locations pages, and
report the job board addresses, city names and general inboxes found there.
"""
import concurrent.futures as cf
import html
import json
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36", "Accept": "text/html,*/*"}
SITES = """
bridgepointib.com stephens.com texascapitalbank.com mhtpartners.com foundersib.com generational.com hamptonrock.com
kratoscapital.com pinecrestcap.com teloscap.com commercestreetcapital.com nrgcap.com stonegateinc.com allcapcorp.com
chartwellfa.com hilltopsecurities.com ehmuni.com stout.com weaver.com tenoaksenergyadvisors.com carnegiepoint.com
transituscapital.com capitalalliance.com vertess.com whitleypenn.com westlakesecurities.com
gulfstargroup.com pphb.com pickeringenergypartners.com postoakgroup.com chironfinance.com romanchukco.com hgp.com
eiapartners.com detring.com entoro.com intrepidfp.com petrie.com kingspointllc.com smhgroup.com woodrockandco.com pwpartners.com
bddfinancialllc.com gap-advisors.com moelis.com evercore.com lazard.com jefferies.com cantor.com stifel.com pipersandler.com
turnstoneib.com fireclaypartners.com frontierib.com thedvsgroup.com kingsbridgecapitalpartners.com greatplainscp.com ok-om.com
adastraequity.com waypointprivatecapital.com dla-usa.com marinercapitaladvisors.com tfacapitalpartners.com burchco.com
blackarchpartners.com bundygroup.com 7mileadvisors.com pbandw.com andersonleneave.com decisionpointint.com dragonflycapital.com
tobinandco.com greerwalker.com providenceadvisorsllc.com robertsonfoley.com fennebresque.com fiduspartners.com vikingmergers.com
cbh.com capstonepartners.com
frostbank.com amegybank.com bokfinancial.com plainscapital.com ozk.com simmonsbank.com southstatebank.com origin.bank vistabank.com
susserbank.com texassecuritybank.com northdallasbank.com inwoodbank.com prosperitybankusa.com firsthorizon.com triumphfinancial.com
thirdcoast.bank bankencore.com pegasusbankdallas.com comerica.com cadencebank.com stellar.bank gulfcapitalbank.com woodforest.com
sunflowerbank.com veritexbank.com bancfirst.bank happybank.com
commercebank.com umb.com countryclubbank.com crossfirstbank.com busey.com academybank.com arvest.com enterprisebank.com
equitybank.com centralbank.net nbkc.com securitybankkc.com capfed.com intrustbank.com lead.bank greatsouthernbank.com
firstcitizens.com pnfp.com synovus.com atlanticunionbank.com ucbi.com htb.com localfirstbank.com townebank.com amerisbank.com
dogwoodstatebank.com liveoakbank.com citizensbank.com
""".split()
ATS = ['myworkdayjobs.com', 'myworkdaysite.com', 'greenhouse.io', 'lever.co', 'workable.com', 'breezy.hr', 'bamboohr.com', 'paylocity.com', 'icims.com', 'ultipro.com', 'ukg.net', 'workforcenow.adp', 'recruiting.adp', 'myjobs.adp', 'dayforcehcm.com', 'successfactors.com', 'taleo.net', 'oraclecloud.com', 'jobvite.com', 'smartrecruiters.com', 'paycomonline.net', 'applicantpro.com', 'applytojob.com', 'ashbyhq.com', 'rippling.com', 'isolvedhire.com', 'tal.net', 'recruitee.com', 'csod.com', 'avature.net', 'phenompeople.com', 'jobs.net', 'teamtailor.com', 'clearcompany.com', 'silkroad.com', 'pinpointhq.com']


def boards(text):
    """Every job board address in the text, found by plain search so that long pages stay quick."""
    low, out = text.lower(), set()
    for d in ATS:
        at = low.find(d)
        while at != -1:
            a, b = at, at + len(d)
            while a > 0 and at - a < 60 and (text[a - 1].isalnum() or text[a - 1] in ".-_"):
                a -= 1
            while b < len(text) and b - at < 130 and text[b] not in " \"'<>\\)\n":
                b += 1
            out.add(html.unescape(text[a:b]))
            at = low.find(d, b)
    return sorted(out)


CITY = re.compile(r"\b(Dallas|Plano|Fort Worth|Houston|Kansas City|Overland Park|Leawood|Charlotte|Little Rock)\b")
MAIL = re.compile(r"\b(?:info|contact|careers|hr|jobs|recruiting|recruitment|inquiries|admin|office|hello|resumes?|humanresources|talent)@[\w.-]+\.\w+", re.I)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=10) as r:
        return r.geturl(), r.read(600000).decode("utf-8", "replace")


def scout(site):
    out = {"site": site}
    text = base = None
    for u in (f"https://www.{site}", f"https://{site}"):
        try:
            base, text = get(u)
            break
        except Exception as e:
            out["error"] = str(e)[:80]
    if text is None:
        return out
    out.pop("error", None)
    out["url"] = base
    t = re.search(r"<title[^>]*>(.*?)</title>", text, re.S | re.I)
    out["title"] = html.unescape(t.group(1)).strip()[:90] if t else ""
    links = {}
    for h in re.findall(r"href=[\"']([^\"'#]+)", text):
        full = urllib.parse.urljoin(base, html.unescape(h))
        if full.startswith("http") and re.search(r"career|join|jobs|work-with|contact|location|offices|opportunit", full, re.I) and not re.search(r"\.(css|js|png|jpg|svg)", full):
            links.setdefault(full, 0)
    order = sorted(links, key=lambda x: (0 if re.search("career|jobs|join", x, re.I) else 1, len(x)))
    career = [x for x in order if re.search("career|jobs|join|opportunit", x, re.I)][:3]
    place = [x for x in order if re.search("contact|location|office", x, re.I)][:2]
    blob = text
    pages = []
    for u in career + place:
        try:
            f, b = get(u)
            blob += b
            pages.append(f)
        except Exception as e:
            pages.append(f"{u} !{str(e)[:30]}")
    out["pages"] = pages
    out["ats"] = boards(blob)[:8]
    plain = blob
    out["cities"] = sorted(set(CITY.findall(plain)))
    out["mail"] = sorted({m.group(0).lower() for m in MAIL.finditer(blob)})[:4]
    return out


BOARDS = {
    "workable": ("https://apply.workable.com/api/v1/widget/accounts/{}", ["bridgepoint-investment-banking-1"]),
    "breezy": ("https://{}.breezy.hr/json", ["fireclay-partners"]),
}


def peek(kind, url, slug):
    try:
        d = json.loads(get(url.format(slug))[1])
        jobs = d["jobs"] if isinstance(d, dict) else d
        return {"site": f"{kind}:{slug}", "url": "", "title": "", "ats": [], "cities": [], "mail": [], "pages": [json.dumps(jobs[:3])[:900]]}
    except Exception as e:
        return {"site": f"{kind}:{slug}", "error": str(e)[:80]}


if __name__ == "__main__":
    import os
    ex = cf.ThreadPoolExecutor(32)
    for kind, (u, slugs) in BOARDS.items():
        for s in slugs:
            print("SCOUT " + json.dumps(peek(kind, u, s)), flush=True)
    jobs = {ex.submit(scout, s): s for s in SITES}
    try:
        for f in cf.as_completed(jobs, timeout=100):
            print("SCOUT " + json.dumps(f.result()), flush=True)
            jobs.pop(f)
    except cf.TimeoutError:
        pass
    for s in jobs.values():
        print("SCOUT " + json.dumps({"site": s, "error": "too slow"}), flush=True)
    os._exit(0)

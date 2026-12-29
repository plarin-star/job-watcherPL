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
SITES = 'melcap.com carletonmckenna.com candlewoodpartners.com reag.com bellmarkpartners.com copperruncap.com footprintcapital.com edgepoint.com fallscapital.com gearworkscapital.com lawrenceevans.com lazearcapital.com leaguepark.com marshberry.com midtowncapadvisors.com bglco.com arkmalibu.com rkca.com silverstonecapitaladvisors.com schneiderdowns.com keybanccm.com hennepinpartners.com cherrytree.com craig-hallum.com northlandsecurities.com aethlon.com madeirapartners.com quazarinc.com bayviewcap.com vermillioncap.com tnma.com blacktorchcapital.com oakridgefinancial.com quetico.com ibgbusiness.com williamandwall.com columbiawestcap.com ardentadvisorygroup.com 2717group.com stifel.com benjaminfedwards.com nolanassoc.com rlhulett.com fortunegroup.com claytoncapitalpartners.com douglasgroup.com mesirow.com livingstonepartners.com peakstonegroup.com pmcf.com dresnerpartners.com auctuscapitalinc.com prairiecap.com sikich.com cabreracapital.com hovdegroup.com performancetrust.com ziegler.com fmicapitaladvisors.com highrockpartners.com lamkinroad.com capitalcitygroup.net dunningcapital.com thecapitalcorp.com watermarkadvisors.com schwabjobs.com fidelity.com vanguardjobs.com edwardjones.com ameriprise.com thrivent.com northwesternmutual.com tiaa.org usaa.com morganstanley.com lpl.com osaic.com nationwide.com countryfinancial.com principal.com creativeplanning.com marinerwealthadvisors.com primefinancial.com carsonwealth.com fciadvisors.com modernwealthmanagement.com aewealthmanagement.com monetagroup.com stlouistrust.com matterfamilyoffice.com visionarywealthadvisors.com zwinc.com rubinbrown.com renaissancefinancial.com plancorp.com buckinghamstrategicwealth.com fortwashington.com johnsoninv.com bartlett1898.com truepointwealth.com mcfadvisors.com fosterandmotley.com wealthquestcorp.com hengeholdcapital.com maicapital.com clearstead.com ancora.net wellspringfa.com griesfinancial.com beaconfa.com journeywealth.com hamiltoncapital.com budrosruhlin.com diamond-hill.com merceradvisors.com wealthenhancement.com orgelwealth.com gradientinvestments.com northrockpartners.com claconnect.com foundationsinvestmentadvisors.com ashtonthomaspw.com wildewealth.com trekfinancial.com unitedplanners.com stokerostler.com captrust.com curicapital.com veratisadvisors.com franklin-street.com trustcompanyofthesouth.com etonadvisors.com delegateadvisors.com parsecfinancial.com braggfinancial.com colonyfamilyoffices.com boysarnold.com novarecapital.com newrepublicpartners.com carrollfinancial.com savantwealth.com hbwealth.com apollonwealth.com globalviewinv.com thefiduciaryalliance.com fostervictor.com colonialtrustadvisors.com greenwoodcapital.com hightoweradvisors.com firstmid.com wintrust.com oldnational.com associatedbank.com parknationalbank.com firstmerchants.com bankatfirst.com westernalliancebancorporation.com centrue.com busey.com bylinebank.com midlandsb.com firstcitizens.com unitedcommunity.com ucbi.com localfirstbank.com liveoakbank.com bellbank.com bremer.com choicebank.com stearnsbank.com enterprisebank.com centralbank.net greatsouthernbank.com emprisebank.com equitybank.com intrustbank.com firstbanks.com midwestbankcentre.com arvest.com cibc.com northerntrust.com hillsbank.com farmersandmerchants.bank fmbank.com wesbanco.com premierbankmidwest.com mechanicsbank.com nationalbankofarizona.com alliancebankofarizona.com heartlandfinancial.com coastalcarolinabank.com southernfirst.com scbt.com carolinaalliance.com'.split()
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


CITY = re.compile(r"\b(Cleveland|Columbus|Cincinnati|Dayton|Akron|Toledo|Minneapolis|St\.? Louis|Kansas City|Overland Park|Leawood|Wichita|Topeka|Chicago|Peoria|Springfield|Phoenix|Scottsdale|Tempe|Tucson|Charlotte|Raleigh|Durham|Greensboro|Winston-Salem|Greenville|Charleston|Columbia)\b")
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

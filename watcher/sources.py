"""The watch list: every employer job board the pipeline reads, with its applicant tracking system.

My personal search: entry-level restructuring, middle-market investment banking, valuation
advisory, private equity / private credit, and credit and commercial banking, focused on
Chicago, Charlotte, Minneapolis, Milwaukee, Columbus, Philadelphia, Pittsburgh and Seattle.
The firms come from my career guide; boutiques and small private equity firms there have no
job board a program can read, so they are not on this list.

Workday boards are read through Workday's second address, wdN.myworkdaysite.com: from
GitHub's servers the usual address (tenant.wdN.myworkdayjobs.com) answers HTTP 429 to
nearly every request, while this one answers normally. JPMorgan Chase's board returns more
than 5,000 postings, so it is requested with the search term "analyst".
"""


def _gh(name, employer, slug=None):
    return {"name": name, "employer": employer, "ats": "greenhouse", "slug": slug or name}


def _lever(name, employer, slug=None):
    return {"name": name, "employer": employer, "ats": "lever", "slug": slug or name}


def _ashby(name, employer, slug=None):
    return {"name": name, "employer": employer, "ats": "ashby", "slug": slug or name}


def _sr(name, employer, company_id):
    return {"name": name, "employer": employer, "ats": "smartrecruiters", "company_id": company_id}


def _oracle(name, employer, host, site, search_term=""):
    return {"name": name, "employer": employer, "ats": "oracle", "host": host, "site": site,
            "search_term": search_term}


def _wd(name, employer, host, tenant, site):
    return {"name": name, "employer": employer, "ats": "workday", "host": host, "tenant": tenant, "site": site}


SOURCES = [
    # Restructuring and valuation advisory
    _gh("alixpartners", "AlixPartners"),
    _wd("houlihanlokey", "Houlihan Lokey", "hl.wd1.myworkdayjobs.com", "hl", "Campus"),
    _wd("rsm", "RSM US", "rsm.wd1.myworkdayjobs.com", "rsm", "RSMCareers"),
    _sr("deloitte", "Deloitte", "Deloitte6"),
    # Middle-market investment banks
    _gh("williamblair", "William Blair"),
    _gh("lincolninternational", "Lincoln International"),
    _wd("baird", "Baird", "baird.wd1.myworkdayjobs.com", "baird", "Careers"),
    _wd("raymondjames", "Raymond James", "raymondjames.wd1.myworkdayjobs.com", "raymondjames", "RaymondJamesCareers"),
    # Private equity and private credit
    _wd("barings", "Barings", "barings.wd1.myworkdayjobs.com", "barings", "Barings"),
    _gh("audax", "Audax Group", slug="audaxgroup"),
    # Credit and commercial banking
    _wd("bmo", "BMO", "bmo.wd3.myworkdayjobs.com", "bmo", "External"),
    _wd("huntington", "Huntington", "huntington.wd12.myworkdayjobs.com", "huntington", "HNBcareers"),
    _wd("pnc", "PNC", "pnc.wd5.myworkdayjobs.com", "pnc", "External"),
    _wd("usbank", "U.S. Bank", "usbank.wd1.myworkdayjobs.com", "usbank", "US_Bank_Careers"),
    _wd("truist", "Truist", "truist.wd1.myworkdayjobs.com", "truist", "Careers"),
    _wd("wellsfargo", "Wells Fargo", "wf.wd1.myworkdayjobs.com", "wf", "WellsFargoJobs"),
    _wd("bankofamerica", "Bank of America", "ghr.wd1.myworkdayjobs.com", "ghr", "Lateral-US"),
    _oracle("jpmorgan", "JPMorgan Chase", "jpmc.fa.oraclecloud.com", "CX_1001", search_term="analyst"),
]

SOURCES_BY_NAME = {s["name"]: s for s in SOURCES}

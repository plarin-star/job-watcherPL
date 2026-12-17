"""The watch list: every employer job board the pipeline reads, with its applicant tracking system.

My search (December 2026): entry-level roles for a May 2027 MS Finance graduate in Chicago,
Charlotte and Atlanta, in middle-market and boutique investment banking, valuation advisory,
Big 4 and accounting firm deal advisory, turnaround and restructuring advisory, and commercial
banking credit programs (private equity and private credit stay in the data).
Firms whose job board a program cannot read are listed in data/manual_firms.json, which the
"Check by hand" page shows.

Workday boards are read through Workday's second address, wdN.myworkdaysite.com: from
GitHub's servers the usual address (tenant.wdN.myworkdayjobs.com) answers HTTP 429 to
nearly every request, while this one answers normally. JPMorgan Chase's board returns more
than 5,000 postings and Capital One's more than Workday's 2,000-result cap, so both are
requested with the search term "analyst". Harris Williams (owned by PNC) posts on PNC's board,
which is over the cap, so it has its own source: PNC's board searched for "M&A". Capstone
Partners (owned by Huntington) is read the same way, from Huntington's board searched for "Capstone".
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


def _wd(name, employer, host, tenant, site, search_term=""):
    out = {"name": name, "employer": employer, "ats": "workday", "host": host, "tenant": tenant, "site": site}
    if search_term:
        out["search_term"] = search_term
    return out


SOURCES = [
    # Restructuring and valuation advisory
    _gh("alixpartners", "AlixPartners"),
    _wd("houlihanlokey", "Houlihan Lokey", "hl.wd1.myworkdayjobs.com", "hl", "Campus"),
    _wd("rsm", "RSM US", "rsm.wd1.myworkdayjobs.com", "rsm", "RSMCareers"),
    _sr("deloitte", "Deloitte", "Deloitte6"),
    _wd("pwc", "PwC", "pwc.wd3.myworkdayjobs.com", "pwc", "US_Entry_Level_Careers"),
    _wd("ankura", "Ankura", "ankura.wd5.myworkdayjobs.com", "ankura", "Ankura"),
    _lever("portagepoint", "Portage Point Partners", slug="portagepointpartners"),
    _ashby("riveron", "Riveron"),
    # Middle-market and boutique investment banks
    _gh("williamblair", "William Blair"),
    _gh("lincolninternational", "Lincoln International"),
    _wd("baird", "Baird", "baird.wd1.myworkdayjobs.com", "baird", "Careers"),
    _wd("raymondjames", "Raymond James", "raymondjames.wd1.myworkdayjobs.com", "raymondjames", "RaymondJamesCareers"),
    _wd("keybank", "KeyBanc Capital Markets", "keybank.wd5.myworkdayjobs.com", "keybank", "External_Career_Site"),
    _wd("harriswilliams", "Harris Williams (PNC)", "pnc.wd5.myworkdayjobs.com", "pnc", "External", search_term="M&A"),
    _wd("capstone", "Capstone Partners (Huntington)", "huntington.wd12.myworkdayjobs.com", "huntington", "HNBcareers",
        search_term="Capstone"),
    _wd("regions", "Regions", "regions.wd5.myworkdayjobs.com", "regions", "Regions_Careers"),
    _gh("briley", "B. Riley Securities", slug="brileysecurities"),
    _lever("dadavidson", "D.A. Davidson"),
    _gh("ftpartners", "FT Partners", slug="financialtechnologypartners"),
    _wd("fifththird", "Fifth Third", "fifththird.wd5.myworkdayjobs.com", "fifththird", "53careers"),
    _wd("mtb", "M&T Bank", "mtb.wd5.myworkdayjobs.com", "mtb", "MTB"),
    _wd("rbccm", "RBC Capital Markets", "rbc.wd3.myworkdayjobs.com", "rbc", "RBCGLOBAL1"),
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
    _wd("capitalone", "Capital One", "capitalone.wd12.myworkdayjobs.com", "capitalone", "Capital_One",
        search_term="analyst"),
    _wd("ally", "Ally", "ally.wd1.myworkdayjobs.com", "ally", "Ally"),
    _wd("northerntrust", "Northern Trust", "ntrs.wd1.myworkdayjobs.com", "ntrs", "northerntrust"),
    _oracle("jpmorgan", "JPMorgan Chase", "jpmc.fa.oraclecloud.com", "CX_1001", search_term="analyst"),
]

# The biggest banks and firms; every other source is middle-market, boutique or regional.
LARGE = {"deloitte", "pwc", "ally", "northerntrust", "rbccm", "bmo", "usbank", "wellsfargo", "bankofamerica", "capitalone", "jpmorgan"}
for _s in SOURCES:
    _s["tier"] = "large" if _s["name"] in LARGE else "mid"

SOURCES_BY_NAME = {s["name"]: s for s in SOURCES}

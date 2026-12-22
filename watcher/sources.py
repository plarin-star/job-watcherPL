"""The watch list: every employer job board the pipeline reads, with its applicant tracking system.

My search (December 22, 2026): entry-level investment banking and commercial banking roles for a
May 2027 MS Finance graduate in Dallas, Kansas City, Houston and Charlotte, with middle-market
firms and regional and small banks first. The firms worth writing to, whether or not their board
is read here, are in data/firms.json, which the "Firms to email" page shows.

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


def _workable(name, employer, slug):
    return {"name": name, "employer": employer, "ats": "workable", "slug": slug}


def _breezy(name, employer, slug):
    return {"name": name, "employer": employer, "ats": "breezy", "slug": slug}


def _ukg(name, employer, host, company, board):
    return {"name": name, "employer": employer, "ats": "ultipro", "host": host, "company": company, "board": board}


def _adp(name, employer, cid, cc_id):
    return {"name": name, "employer": employer, "ats": "adp", "cid": cid, "cc_id": cc_id}


def _paylocity(name, employer, board):
    return {"name": name, "employer": employer, "ats": "paylocity", "board": board}


def _phenom(name, employer, host):
    return {"name": name, "employer": employer, "ats": "phenom", "host": host}


SOURCES = [
    # Middle-market and boutique investment banks
    _workable("bridgepoint", "Bridgepoint Investment Banking", "bridgepoint-investment-banking-1"),
    _ukg("stephens", "Stephens", "recruiting2.ultipro.com", "STE1004", "fbeef081-b55b-0ae3-a2ac-7b4fb3db6826"),
    _breezy("fireclay", "Fireclay Partners", "fireclay-partners"),
    _wd("texascapital", "Texas Capital", "texascapitalbank.wd12.myworkdayjobs.com", "texascapitalbank", "Careers"),
    _wd("pipersandler", "Piper Sandler", "pipersandler.wd501.myworkdayjobs.com", "pipersandler", "Piper_Sandler_Careers"),
    _wd("stout", "Stout", "stout.wd5.myworkdayjobs.com", "stout", "Stout-Careers"),
    _wd("houlihanlokey", "Houlihan Lokey", "hl.wd1.myworkdayjobs.com", "hl", "Campus"),
    _gh("williamblair", "William Blair"),
    _gh("lincolninternational", "Lincoln International"),
    _wd("baird", "Baird", "baird.wd1.myworkdayjobs.com", "baird", "Careers"),
    _wd("raymondjames", "Raymond James", "raymondjames.wd1.myworkdayjobs.com", "raymondjames", "RaymondJamesCareers"),
    _lever("dadavidson", "D.A. Davidson"),
    _wd("capstone", "Capstone Partners (Huntington)", "huntington.wd12.myworkdayjobs.com", "huntington", "HNBcareers",
        search_term="Capstone"),
    _wd("harriswilliams", "Harris Williams (PNC)", "pnc.wd5.myworkdayjobs.com", "pnc", "External", search_term="M&A"),
    _gh("briley", "B. Riley Securities", slug="brileysecurities"),
    _sr("deloitte", "Deloitte", "Deloitte6"),
    _wd("moelis", "Moelis & Company", "moelis.wd1.myworkdayjobs.com", "moelis", "Experienced-Hires"),
    _oracle("lazard", "Lazard", "icbpjb.fa.ocs.oraclecloud.com", "LazardProfessionalCareers"),
    # Small and regional banks
    _wd("umb", "UMB Bank", "umb.wd1.myworkdayjobs.com", "umb", "UMBExternal"),
    _phenom("commerce", "Commerce Bank", "careers.commercebank.com"),
    _wd("fnbo", "FNBO", "firstnational.wd12.myworkdayjobs.com", "firstnational", "fnbocareers"),
    _paylocity("intrust", "INTRUST Bank", "7e29cd4a-7d58-498a-9ede-ac9d3f6a8af0"),
    _paylocity("securitybankkc", "Security Bank of Kansas City", "4c1d6cad-565c-4712-be98-6974fa8cc6d6"),
    _adp("nbkc", "nbkc bank", "7fda5c87-512f-4538-a009-52effd9fc43c", "19000101_000001"),
    _wd("simmons", "Simmons Bank", "simmonsbank.wd5.myworkdayjobs.com", "simmonsbank", "SimmonsCareers"),
    _ukg("happystate", "Happy State Bank (Centennial)", "recruiting.ultipro.com", "CEN1011CENBA",
         "51298f34-52ec-478d-bafa-d62ea4ea8c52"),
    _ukg("susser", "Susser Bank", "recruiting2.ultipro.com", "SUS1004SUSR", "e3cec380-56d8-4be1-9958-d9c8c585755d"),
    _adp("thirdcoast", "Third Coast Bank", "5bdddc39-8e77-4136-b616-9be18ec82e52", "9200436546530_2"),
    _adp("prosperity", "Prosperity Bank", "009d7dae-06f5-4976-bb97-c97601e32efe", "19000101_000001"),
    _paylocity("sunflower", "Sunflower Bank", "5b273a87-9d89-4524-a01c-ea292c036c32"),
    _phenom("frost", "Frost Bank", "careers.frostbank.com"),
    {"name": "bokf", "employer": "BOK Financial", "ats": "successfactors", "host": "jobs.bokf.com",
     "search_term": "commercial"},
    {"name": "amegy", "employer": "Amegy Bank (Zions)", "ats": "peopleadmin", "host": "careers.amegybank.com"},
    _phenom("southstate", "SouthState Bank", "careers.southstatebank.com"),
    _phenom("pinnacle", "Pinnacle / Synovus", "careers.synovus.com"),
    _oracle("firsthorizon", "First Horizon", "ibpwjb.fa.ocs.oraclecloud.com", "CX_1"),
    _ukg("townebank", "TowneBank", "recruiting.ultipro.com", "TOW1004", "f7640ed7-29f8-4907-9406-d531c2965ffa"),
    _wd("regions", "Regions", "regions.wd5.myworkdayjobs.com", "regions", "Regions_Careers"),
    _wd("fifththird", "Fifth Third", "fifththird.wd5.myworkdayjobs.com", "fifththird", "53careers"),
    _wd("huntington", "Huntington", "huntington.wd12.myworkdayjobs.com", "huntington", "HNBcareers"),
    _wd("keybank", "KeyBank", "keybank.wd5.myworkdayjobs.com", "keybank", "External_Career_Site"),
    _wd("truist", "Truist", "truist.wd1.myworkdayjobs.com", "truist", "Careers"),
    # National banks
    _wd("pnc", "PNC", "pnc.wd5.myworkdayjobs.com", "pnc", "External"),
    _wd("rbccm", "RBC Capital Markets", "rbc.wd3.myworkdayjobs.com", "rbc", "RBCGLOBAL1"),
    _wd("bmo", "BMO", "bmo.wd3.myworkdayjobs.com", "bmo", "External"),
    _wd("usbank", "U.S. Bank", "usbank.wd1.myworkdayjobs.com", "usbank", "US_Bank_Careers"),
    _wd("wellsfargo", "Wells Fargo", "wf.wd1.myworkdayjobs.com", "wf", "WellsFargoJobs"),
    _wd("bankofamerica", "Bank of America", "ghr.wd1.myworkdayjobs.com", "ghr", "Lateral-US"),
    _wd("capitalone", "Capital One", "capitalone.wd12.myworkdayjobs.com", "capitalone", "Capital_One",
        search_term="analyst"),
    _wd("ally", "Ally", "ally.wd1.myworkdayjobs.com", "ally", "Ally"),
    _oracle("jpmorgan", "JPMorgan Chase", "jpmc.fa.oraclecloud.com", "CX_1001", search_term="analyst"),
]

# The national banks and global platforms; every other source is middle-market, regional or small.
LARGE = {"deloitte", "moelis", "lazard", "pnc", "rbccm", "bmo", "usbank", "wellsfargo", "bankofamerica",
         "capitalone", "ally", "jpmorgan"}
for _s in SOURCES:
    _s["tier"] = "large" if _s["name"] in LARGE else "mid"

SOURCES_BY_NAME = {s["name"]: s for s in SOURCES}

"""The watch list: every employer job board the pipeline reads, with its applicant tracking system.

My search (December 29, 2026): entry-level investment banking, commercial banking and financial
advising or planning roles for a May 2027 MS Finance graduate in Ohio, Minneapolis, Kansas,
Missouri, Illinois, Arizona and the Carolinas (watcher/cities.py). The firms worth writing to, whether or not their board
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
    _wd("northland", "Northland Securities", "firstnational.wd12.myworkdayjobs.com", "firstnational", "northlandcareers"),
    _ukg("mesirow", "Mesirow", "recruiting2.ultipro.com", "MES1003MFAC", "69451223-cdce-4faf-9407-23a2cd5ac83b"),
    _ukg("marshberry", "MarshBerry", "recruiting.ultipro.com", "MAR1036MBCI", "0127d5ea-e4e8-48ee-a74a-cc71dcd13133"),
    _adp("ziegler", "Ziegler", "43c38b06-45d4-4a3e-b934-7559b88c2d3e", "19000101_000001"),
    _paylocity("fmi", "FMI Capital Advisors", "3ddc8fe2-a254-4c40-892b-246e6be82478"),
    # Financial advising and planning firms
    _wd("focuspartners", "Focus Partners Wealth", "ffpar.wd108.myworkdayjobs.com", "ffpar", "External"),
    _wd("wealthenhancement", "Wealth Enhancement", "wealthenhancement.wd1.myworkdayjobs.com", "wealthenhancement",
        "WEG_Careers"),
    _wd("cla", "CliftonLarsonAllen", "cliftonlarsonallen.wd115.myworkdayjobs.com", "cliftonlarsonallen", "CLA",
        search_term="wealth"),
    _ashby("mariner", "Mariner", "mariner-careers"),
    _gh("curi", "Curi Capital", "curicapital"),
    _gh("edelman", "Edelman Financial Engines", "edelmanfinancialenginesllc"),
    _adp("moneta", "Moneta", "cc13045b-c46e-410a-bcfa-b9467caa4a3b", "19000101_000001"),
    _adp("benjaminfedwards", "Benjamin F. Edwards", "4e85847b-233b-48a2-bf6b-34d2d2ba9ffb", "19000101_000001"),
    _adp("modernwealth", "Modern Wealth Management", "bf29a698-96c4-48f0-9986-51fbea66262e", "19000101_000001"),
    _breezy("matter", "Matter Family Office", "matter-family-office"),
    _wd("thrivent", "Thrivent", "thrivent.wd5.myworkdayjobs.com", "thrivent", "external"),
    _wd("ameriprise", "Ameriprise", "ameriprise.wd5.myworkdayjobs.com", "ameriprise", "Ameriprise"),
    _wd("fidelity", "Fidelity Investments", "fmr.wd1.myworkdayjobs.com", "fmr", "FidelityCareers"),
    _wd("vanguard", "Vanguard", "vanguard.wd5.myworkdayjobs.com", "vanguard", "vanguard_external"),
    _wd("morganstanley", "Morgan Stanley", "ms.wd5.myworkdayjobs.com", "ms", "External", search_term="wealth management"),
    _wd("lpl", "LPL Financial", "lplfinancial.wd1.myworkdayjobs.com", "lplfinancial", "External"),
    _wd("usaa", "USAA", "usaa.wd1.myworkdayjobs.com", "usaa", "USAAJOBSWD", search_term="financial"),
    _wd("tiaa", "TIAA", "tiaa.wd1.myworkdayjobs.com", "tiaa", "Search", search_term="wealth"),
    _wd("northerntrust", "Northern Trust", "ntrs.wd1.myworkdayjobs.com", "ntrs", "northerntrust", search_term="wealth"),
    # Small and regional banks
    _wd("wintrust", "Wintrust", "wintrust.wd1.myworkdayjobs.com", "wintrust", "Search"),
    _wd("associatedbank", "Associated Bank", "associatedbank.wd1.myworkdayjobs.com", "associatedbank", "external_careers"),
    _wd("westernalliance", "Western Alliance Bank", "westernalliancebank.wd5.myworkdayjobs.com", "westernalliancebank", "WAB"),
    _wd("enterprisebank", "Enterprise Bank & Trust", "osv-enterprise.wd1.myworkdayjobs.com", "osv_enterprise",
        "EnterpriseBankTrust_Jobs"),
    _wd("wesbanco", "WesBanco", "wesbanco.wd504.myworkdayjobs.com", "wesbanco", "External"),
    _wd("midlandstates", "Midland States Bank", "midlandsb.wd1.myworkdayjobs.com", "midlandsb", "msbcareers"),
    _wd("liveoak", "Live Oak Bank", "liveoakbancshares.wd1.myworkdayjobs.com", "liveoakbancshares", "Live_Oak"),
    _ukg("emprise", "Emprise Bank", "recruiting.ultipro.com", "EMP1009EMPR", "66cc7cd1-2035-478e-9190-3061cc7cec2a"),
    _ukg("parknational", "Park National Bank", "recruiting.ultipro.com", "PAR1025PNATB",
         "78198a68-8e94-4f76-b970-3a27214b2ee3"),
    _adp("greatsouthern", "Great Southern Bank", "1f4ddea1-a440-47f1-b6ad-7e89bd54df6e", "19000101_000001"),
    _wd("umb", "UMB Bank", "umb.wd1.myworkdayjobs.com", "umb", "UMBExternal"),
    _phenom("commerce", "Commerce Bank", "careers.commercebank.com"),
    _wd("fnbo", "FNBO", "firstnational.wd12.myworkdayjobs.com", "firstnational", "fnbocareers"),
    _paylocity("intrust", "INTRUST Bank", "7e29cd4a-7d58-498a-9ede-ac9d3f6a8af0"),
    _paylocity("securitybankkc", "Security Bank of Kansas City", "4c1d6cad-565c-4712-be98-6974fa8cc6d6"),
    _adp("nbkc", "nbkc bank", "7fda5c87-512f-4538-a009-52effd9fc43c", "19000101_000001"),
    _wd("simmons", "Simmons Bank", "simmonsbank.wd5.myworkdayjobs.com", "simmonsbank", "SimmonsCareers"),
    _paylocity("sunflower", "Sunflower Bank", "5b273a87-9d89-4524-a01c-ea292c036c32"),
    {"name": "bokf", "employer": "BOK Financial", "ats": "successfactors", "host": "jobs.bokf.com",
     "search_terms": ["credit", "analyst", "commercial", "associate", "accelerated career track", "underwriter"]},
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

# The well-known national firms; every other source is middle-market, regional or small.
LARGE = {"deloitte", "moelis", "lazard", "pnc", "rbccm", "bmo", "usbank", "wellsfargo", "bankofamerica",
         "capitalone", "ally", "jpmorgan", "fidelity", "vanguard", "morganstanley", "ameriprise", "thrivent",
         "lpl", "usaa", "tiaa", "northerntrust", "houlihanlokey", "raymondjames"}
for _s in SOURCES:
    _s["tier"] = "large" if _s["name"] in LARGE else "mid"

SOURCES_BY_NAME = {s["name"]: s for s in SOURCES}

"""The title rule: decides whether a posting is in my search, and which of my fields it is in.

My search (December 29, 2026) is entry-level, full-time roles for a May 2027 MS Finance graduate
in three fields:

- banking:     investment banking (IB), M&A, mergers, capital markets (ECM, DCM), corporate
               finance, financial sponsors, corporate development, industry coverage, public
               finance, leveraged finance, private capital / placements, capital advisory, debt
               advisory, and restructuring or special situations teams (named as an analyst seat)
- commercial:  commercial banking and commercial real estate banking, corporate banking, middle
               market and business banking, credit analysis, underwriting, lending, asset-based
               lending (ABL), leveraged finance, private credit, SBA lending, and banks' own banker
               and credit training programs
- advising:    financial advising and planning: financial advisor, financial planner, paraplanner,
               wealth planning, associate wealth advisor, client associate at a wealth firm,
               and advisor training programs

Advising has its own short rule (is_advising below), because its titles rarely say "analyst". For
the first two fields, a title is in my search when, matching whole words in the lower-cased title:

1. it has a role word: "analyst", "associate", "underwriter" or "trainee"; and
2. it matches at least one field above; and
3. it has no seniority word: "senior", "sr", "principal", "lead", "manager", "director",
   "vice president", "vp", "avp", "head", "chief", "managing", "partner", "executive"; and
4. it is not an internship ("intern", "internship", "summer", "co-op") and not a numbered
   senior level (the role word followed by III, IV, V, VI or 3 to 9; I and II are entry); and
5. it has no excluded word (EXCLUDE below): consumer, mortgage, wealth, compliance, operations,
   technology, quantitative and similar work that is not banking or credit analysis; and
6. in investment banking, "associate" is the rung above analyst (2-3 years of banking or an
   MBA), so a title whose only role word is "associate" does not count for that field. It still
   counts for commercial banking.

A bank's training program ("Banker Development Program", "Credit Training Program", "Commercial
Banking Rotational Program") counts as commercial banking without steps 1 and 3, because its title
often names the job it leads to ("Banker Development Program: Portfolio Manager Path").

Examples in:  "Investment Banking Analyst" (banking), "Commercial Banking Credit Analyst"
              (commercial), "Commercial Real Estate Associate" (commercial), "June 2027 Banker
              Development Program" (commercial).
              "Associate Wealth Advisor", "Paraplanner", "Client Service Associate" (advising).
Examples out: "Senior Credit Analyst" (seniority), "2027 Summer Analyst, Investment Banking"
              (internship), "Investment Banking Associate" (associate rung), "Mortgage Underwriter"
              (excluded), "Loan Operations Analyst" (excluded), "Personal Banker Associate" (excluded),
              "Financial Planning & Analysis Analyst" (corporate budgeting, not advising).
"""

import re

FIELDS = ["banking", "commercial", "advising"]

FIELD_LABELS = {
    "banking": "Investment banking",
    "commercial": "Commercial banking",
    "advising": "Financial advising & planning",
}


def _words(*phrases):
    return re.compile(r"(?<![a-z])(?:" + "|".join(re.escape(p) for p in phrases) + r")(?![a-z])")


ROLE = _words("analyst", "analysts", "associate", "associates", "underwriter", "trainee")

FIELD_RULES = {
    "banking": _words(
        "investment banking", "investment bank", "investment banker", "ib", "m&a", "mergers", "mergers & acquisitions",
        "capital markets", "equity capital markets", "debt capital markets", "ecm", "dcm",
        "corporate finance", "financial sponsors", "sponsor coverage", "corporate development",
        "capital advisory", "debt advisory", "capital solutions",
        # other kinds of investment banking: industry coverage groups, public finance, leveraged
        # finance, private capital and placements, secondaries and capital structure advisory
        "coverage", "industry coverage", "public finance", "leveraged finance", "private capital",
        "private capital markets", "private placement", "private placements", "fund placement",
        "secondary advisory", "secondaries advisory", "capital structure advisory", "strategic advisory",
        "financial institutions group", "fig", "restructuring", "special situations",
    ),
    "commercial": _words(
        "credit", "underwriting", "underwriter", "lending", "loan", "loans", "commercial banking",
        "commercial bank", "commercial banker", "commercial associate", "commercial analyst",
        "commercial real estate", "cre", "real estate banking", "corporate banking", "corporate client",
        "corporate bank", "middle market", "business banking", "specialized industries", "energy banking",
        "leveraged finance", "private credit", "direct lending", "asset-based lending",
        "asset based lending", "abl", "asset-backed finance", "asset backed finance", "sba",
        "relationship management",
    ),
}

# Banks' own training programs, which often name the job they lead to instead of a role word.
PROGRAM = re.compile(
    r"(?<![a-z])(?:bank(?:er|ing)?|credit|lending|commercial)(?![a-z]).{0,40}"
    r"(?:development|training|rotational|early career|trainee) program(?![a-z])")

SENIORITY = _words(
    "senior", "sr", "principal", "lead", "manager", "director", "vice president", "vp", "avp",
    "head", "chief", "managing", "partner", "executive",
)
# Numbered levels: "Underwriter IV" or "Credit Analyst 5" are senior rungs; I and II are entry.
HIGH_LEVEL = re.compile(r"(?<![a-z])(?:analyst|associate|underwriter|consultant)\s+(?:iii|iv|v|vi|[3-9])(?![a-z0-9])")
INTERNSHIP = _words("intern", "interns", "internship", "internships", "summer", "co-op")
EXCLUDE = _words(
    "advisor", "adviser", "sales", "insurance", "compliance", "fraud", "crime", "crimes", "sanctions",
    "aml", "kyc", "mortgage", "consumer", "consumer lending", "consumer banking", "consumer credit", "card",
    "cards", "collections", "servicing", "operations", "processor", "software", "engineer",
    "developer", "it", "investor relations", "wealth", "personal", "controller", "controllers",
    "control", "trader", "trading", "data", "reporting", "product", "experienced associate", "lateral",
    "audit", "retail", "pwm", "private wealth", "private bank", "operational risk", "quantitative",
    "stress", "stress testing", "deposit", "treasury", "marketing", "teller", "branch", "administration",
    "closing", "military", "technology risk", "human resources", "valuation control", "appraisal",
    "hedge funds", "home", "auto", "student loan", "student loans", "student lending", "document", "documentation", "disputes",
    "program manager", "salesforce",
)
# Financial advising and planning. Titles that name the job...
ADVISING = re.compile(
    r"(?<![a-z])(?:"
    r"(?:financial|wealth|investment|retirement)(?: management| services| solutions)? (?:advisor|adviser|planner|consultant)s?"
    r"|paraplanners?"
    r"|(?:financial|wealth|estate) planning(?: \w+)? (?:analyst|associate|specialist|assistant)"
    r"|(?:wealth|private wealth|private client)(?: \w+){0,2} (?:analyst|associate|trainee)"
    r"|(?:advisor|adviser|advisory) (?:associate|trainee|analyst)"
    r"|(?:registered |brokerage |wealth )?client (?:service |services |relationship )?associate"
    r"|financial representative"
    r"|(?:advisor|adviser|wealth|financial planning)(?: \w+){0,3} (?:program|academy)(?: \w+)?"
    r")(?![a-z])")
# ...and words that mean another job, or one that needs years of experience or a book of clients.
NOT_ADVISING = _words(
    "analysis", "fp&a", "commercial", "treasury", "tax", "mortgage", "credit", "corporate", "institutional",
    "operations", "operational", "technology", "engineer", "software", "data", "product", "compliance", "risk",
    "marketing", "audit", "recruiter", "recruiting", "trust administration", "onboarding", "supervision",
    "supervisor", "experienced", "branch", "human resources", "underwriter", "insurance", "strategist",
    "part-time", "part time", "governance", "legal", "counsel", "accounting", "investment banking",
    "equity research", "reporting", "crime", "fraud", "transformation", "talent", "leader", "expert",
    "private wealth advisor", "family wealth", "certified", "cfp", "estate",
)


def is_advising(title: str) -> bool:
    """True for an entry-level financial advising or planning title (lower-cased)."""
    return bool(ADVISING.search(title)) and not (
        NOT_ADVISING.search(title) or SENIORITY.search(title) or INTERNSHIP.search(title)
        or re.search(r"(?<![a-z])(?:iii|iv|v|vi)(?![a-z])", title))


# A title that is only the role: "Analyst", "Associate I", "Analyst (Current Student - Remote)".
BARE_TITLE = re.compile(r"(?:financial )?(?:analyst|associate|underwriter)s?(?: i| ii| i/ii)?(?:\s*[(,-].*)?$")
# Role words other than "associate": a title with one of these is an analyst-level title.
ENTRY_ROLE = _words("analyst", "analysts", "underwriter", "trainee")
# Fields where "associate" means the post-analyst rung.
ASSOCIATE_IS_SENIOR = ("banking",)


def _clean(title):
    t = " ".join((title or "").lower().split())
    # "IT Services" is a banking industry group (Houlihan Lokey), not an IT job.
    return t.replace("it services", "tech services")


def fields(title: str, department: str = "") -> list:
    """The fields a title belongs to, in FIELDS order. Empty when it is not in my search.

    Small firms often post a bare "Analyst"; when the title names no field at all, the posting's
    department is matched instead (for example Fireclay Partners' "Investment Banking").
    """
    t = _clean(title)
    if is_advising(t):
        return ["advising"]
    if PROGRAM.search(t) and not INTERNSHIP.search(t) and not EXCLUDE.search(t):
        return ["commercial"]
    if (not ROLE.search(t) or SENIORITY.search(t) or HIGH_LEVEL.search(t) or INTERNSHIP.search(t)
            or EXCLUDE.search(t)):
        return []
    found = [f for f in FIELD_RULES if FIELD_RULES[f].search(t)]
    if not found and BARE_TITLE.match(t):
        found = [f for f in FIELD_RULES if FIELD_RULES[f].search(_clean(department))]
    if not ENTRY_ROLE.search(t):  # only "associate"
        found = [f for f in found if f not in ASSOCIATE_IS_SENIOR]
    return found


def in_role(title: str) -> bool:
    return bool(fields(title))

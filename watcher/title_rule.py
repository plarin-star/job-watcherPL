"""The title rule: decides whether a posting is in my search, and which of my fields it is in.

My search is entry-level, full-time roles for a May 2027 MS Finance graduate, in five fields:

- restructuring:   restructuring, turnaround, distressed, bankruptcy, special situations,
                   liability management, interim management
- banking:         investment banking (IB), M&A, mergers, capital markets (ECM, DCM), corporate
                   finance, financial sponsors, corporate development, industry coverage, public
                   finance, leveraged finance, private capital / placements, secondary advisory,
                   capital structure advisory, financial institutions group (FIG)
- valuation:       valuation and deal advisory, including Big 4 deal teams: valuation(s),
                   financial advisory, transaction advisory, transaction services, due diligence,
                   fairness opinion, purchase price allocation, transaction opinions, board
                   advisory, deal advisory, deals, M&A advisory, quality of earnings
- private_equity:  private equity, buyout(s), growth equity, investment analyst/associate,
                   investments analyst/associate
- credit:          credit, underwriting / underwriter, lending, loan(s), commercial banking,
                   corporate banking, leveraged finance, private credit, direct lending,
                   asset-based lending (ABL), middle market banking, asset-backed finance

A title is in my search when, matching whole words in the lower-cased title:

1. it has a role word: "analyst", "associate", "consultant" or "underwriter"; and
2. it matches at least one field above; and
3. it has no seniority word: "senior", "sr", "principal", "lead", "manager", "director",
   "vice president", "vp", "avp", "head", "chief", "managing", "partner", "executive"; and
4. it is not an internship ("intern", "internship", "summer", "co-op") and not a numbered
   senior level (the role word followed by III, IV, V, VI or 3 to 9; I and II are entry); and
5. it has no excluded word: "advisor", "adviser", "sales", "insurance", "compliance",
   "fraud", "crime(s)", "sanctions", "aml", "kyc", "mortgage", "consumer lending",
   "consumer banking", "consumer credit", "card", "collections", "servicing", "operations",
   "processor", "software", "engineer", "developer", "it", "investor relations", "wealth",
   "personal", "controller(s)", "control", "trader", "trading", "data", "reporting", "product",
   "experienced associate", "lateral", "audit", "retail", "pwm", "private wealth"; and
6. in investment banking and private equity, "associate" is the rung above analyst (2-3 years
   of banking or an MBA), so a title whose only role word is "associate" does not count for
   those two fields. It still counts for restructuring, valuation and credit.

Examples in:  "Investment Banking Analyst" (banking), "Restructuring Consultant" (restructuring),
              "Valuation Advisory Analyst" (valuation), "Commercial Banking Credit Analyst" (credit),
              "Associate, Private Credit" (credit).
Examples out: "Senior Credit Analyst" (seniority), "2026 Summer Analyst, Investment Banking"
              (internship), "Investment Banking Associate" (associate rung), "Mortgage Underwriter"
              (excluded), "Loan Operations Analyst" (excluded),
              "Software Engineer" (no role or field).
"""

import re

FIELDS = ["restructuring", "banking", "valuation", "private_equity", "credit"]

FIELD_LABELS = {
    "restructuring": "Restructuring",
    "banking": "Investment banking",
    "valuation": "Valuation & deal advisory",
    "private_equity": "Private equity",
    "credit": "Credit and commercial banking",
}


def _words(*phrases):
    return re.compile(r"(?<![a-z])(?:" + "|".join(re.escape(p) for p in phrases) + r")(?![a-z])")


ROLE = _words("analyst", "analysts", "associate", "associates", "consultant", "underwriter")

FIELD_RULES = {
    "restructuring": _words(
        "restructuring", "turnaround", "turnarounds", "distressed", "bankruptcy", "special situations",
        "liability management", "interim management",
    ),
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
        "financial institutions group", "fig",
    ),
    "valuation": _words(
        "valuation", "valuations", "financial advisory", "transaction advisory", "transaction services",
        "due diligence", "fairness opinion", "fairness opinions", "purchase price allocation",
        "transaction opinions", "board advisory",
        # Big 4 and accounting firms' deal teams
        "deal advisory", "deals", "quality of earnings", "financial due diligence",
        "transaction diligence", "transaction support", "transaction strategy",
    ),
    "private_equity": _words(
        "private equity", "buyout", "buyouts", "growth equity", "investment analyst",
        "investment associate", "investments analyst", "investments associate",
    ),
    "credit": _words(
        "credit", "underwriting", "underwriter", "lending", "loan", "loans", "commercial banking",
        "corporate banking", "leveraged finance", "private credit", "direct lending",
        "asset-based lending", "asset based lending", "abl", "middle market banking",
        "asset-backed finance", "asset backed finance",
    ),
}

SENIORITY = _words(
    "senior", "sr", "principal", "lead", "manager", "director", "vice president", "vp", "avp",
    "head", "chief", "managing", "partner", "executive",
)
# Numbered levels: "Underwriter IV" or "Credit Analyst 5" are senior rungs; I and II are entry.
HIGH_LEVEL = re.compile(r"(?<![a-z])(?:analyst|associate|underwriter|consultant)\s+(?:iii|iv|v|vi|[3-9])(?![a-z0-9])")
INTERNSHIP = _words("intern", "interns", "internship", "internships", "summer", "co-op")
EXCLUDE = _words(
    "advisor", "adviser", "sales", "insurance", "compliance", "fraud", "crime", "crimes", "sanctions",
    "aml", "kyc", "mortgage", "consumer lending", "consumer banking", "consumer credit", "card",
    "cards", "collections", "servicing", "operations", "processor", "software", "engineer",
    "developer", "it", "investor relations", "wealth", "personal", "controller", "controllers",
    "control", "trader", "trading", "data", "reporting", "product", "experienced associate", "lateral",
    "audit", "retail", "pwm", "private wealth",
)
# Role words other than "associate": a title with one of these is an analyst-level title.
ENTRY_ROLE = _words("analyst", "analysts", "consultant", "underwriter")
# Fields where "associate" means the post-analyst rung.
ASSOCIATE_IS_SENIOR = ("banking", "private_equity")


def _clean(title):
    t = " ".join((title or "").lower().split())
    # "IT Services" is a banking industry group (Houlihan Lokey), not an IT job.
    return t.replace("it services", "tech services")


def fields(title: str) -> list:
    """The fields a title belongs to, in FIELDS order. Empty when it is not in my search."""
    t = _clean(title)
    if (not ROLE.search(t) or SENIORITY.search(t) or HIGH_LEVEL.search(t) or INTERNSHIP.search(t)
            or EXCLUDE.search(t)):
        return []
    found = [f for f in FIELDS if FIELD_RULES[f].search(t)]
    if not ENTRY_ROLE.search(t):  # only "associate"
        found = [f for f in found if f not in ASSOCIATE_IS_SENIOR]
    return found


def in_role(title: str) -> bool:
    return bool(fields(title))

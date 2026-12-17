import pytest

from watcher.title_rule import fields, in_role


@pytest.mark.parametrize("title, expected", [
    ("Investment Banking Analyst", ["banking"]),
    ("IB Analyst - Consumer", ["banking"]),
    ("M&A Analyst - Healthcare", ["banking"]),
    ("Investment Banking Analyst, Industry Coverage - Communications", ["banking"]),
    ("Public Finance Analyst", ["banking"]),
    ("Analyst, Private Capital Markets", ["banking"]),
    ("Graduate Financial Analyst - Corporate Finance (IT Services)", ["banking"]),
    ("2027 Investment Banking Analyst - Chicago", ["banking"]),
    ("Analyst, Mergers & Acquisitions", ["banking"]),
    ("Restructuring Consultant", ["restructuring"]),
    ("Analyst, Capital Advisory (Restructuring)", ["restructuring", "banking"]),
    ("Turnaround and Restructuring Associate", ["restructuring"]),
    ("Valuation Advisory Services Analyst", ["valuation"]),
    ("2027 Financial Analyst, Portfolio Valuation and Fund Advisory Services", ["valuation"]),
    ("Transaction Advisory Associate", ["valuation"]),
    ("Private Equity Analyst", ["private_equity"]),
    ("Commercial Banking Credit Analyst", ["credit"]),
    ("Credit Analyst I/II - Corporate Banking", ["credit"]),
    ("Business Banking Underwriter II", ["credit"]),
    ("Leveraged Finance Analyst", ["banking", "credit"]),
    ("Associate, Private Credit", ["credit"]),
    ("Investment Banking Associate (Leveraged Finance)", ["credit"]),
    ("Associate, Corporate Banking", ["credit"]),
    ("Commercial Associate - Global Commercial Banking", ["credit"]),
    ("2027 Graduate Financial Analyst - Corporate Finance (Consumer Group)", ["banking"]),
    ("Investment Banking Analyst - Technology", ["banking"]),
    ("Experienced Analyst, Transaction Opinions & Board Advisory", ["valuation"]),
    ("Deals - Transaction Services Associate", ["valuation"]),
    ("Deal Advisory Associate - Financial Due Diligence", ["valuation"]),
    ("Quality of Earnings Analyst", ["valuation"]),
])
def test_titles_in_search(title, expected):
    assert fields(title) == expected
    assert in_role(title)


@pytest.mark.parametrize("title", [
    "Software Engineer",
    "Data Analyst",                                         # no field
    "Senior Credit Analyst",                                # seniority
    "Sr. Analyst, Restructuring",                           # seniority
    "Vice President, Leveraged Finance",                    # seniority
    "Restructuring Manager",                                # seniority
    "2026 Summer Analyst - Investment Banking",             # internship
    "Investment Banking Intern",                            # internship
    "Mortgage Underwriter",                                 # excluded
    "Loan Operations Analyst",                              # excluded
    "Consumer Lending Underwriter",                         # excluded
    "Retail Lending Credit Analyst",                        # excluded
    "Underwriter IV - Community Development Banking",       # level IV is senior
    "Credit Analyst 5",                                     # level 5 is senior
    "Experienced Associate, Healthcare M&A",                # post-analyst level
    "Investment Banking Associate - Healthcare",            # associate rung in banking
    "Associate, Capital Advisory",                          # associate rung in banking
    "Investment Associate",                                 # associate rung in private equity
    "Baird Capital Associate - Investment, Global Private Equity",  # associate rung in PE
    "Investment Banking Analyst - Tech (Experienced/Lateral)",       # lateral hire
    "Analyst, PWM Private Capital",                                  # private wealth management
    "Credit Card Fraud Analyst",                            # excluded
    "Private Equity Investor Relations Associate",          # excluded
    "Valuation Control Analyst",                            # excluded
    "Investment Advisor Associate",                         # advisor
    "GFC Investigations Analyst",                           # "investigations" is not "investment"
    "",
    None,
])
def test_titles_not_in_search(title):
    assert fields(title) == []
    assert not in_role(title)

import pytest

from watcher.title_rule import fields, in_role


@pytest.mark.parametrize("title, expected", [
    ("Investment Banking Analyst", ["banking"]),
    ("2027 Investment Banking Analyst - Chicago", ["banking"]),
    ("Analyst, Mergers & Acquisitions", ["banking"]),
    ("Restructuring Consultant", ["restructuring"]),
    ("Analyst, Capital Advisory (Restructuring)", ["restructuring"]),
    ("Turnaround and Restructuring Associate", ["restructuring"]),
    ("Valuation Advisory Services Analyst", ["valuation"]),
    ("2027 Financial Analyst, Portfolio Valuation and Fund Advisory Services", ["valuation"]),
    ("Transaction Advisory Associate", ["valuation"]),
    ("Private Equity Analyst", ["private_equity"]),
    ("Investment Associate", ["private_equity"]),
    ("Commercial Banking Credit Analyst", ["credit"]),
    ("Credit Analyst I/II - Corporate Banking", ["credit"]),
    ("Leveraged Finance Analyst", ["credit"]),
    ("Associate, Private Credit", ["credit"]),
    ("Investment Banking Associate (Leveraged Finance)", ["banking", "credit"]),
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

"""Each applicant tracking system's raw JSON converts to the common columns."""

from watcher.normalize import POSTING_COLUMNS, convert, workday_posted_date

DAY = "2026-11-10"


def src(ats, **extra):
    return {"name": "acme", "employer": "Acme Corp", "ats": ats, **extra}


def check_columns(rows):
    for row in rows:
        assert list(row.keys()) == POSTING_COLUMNS


def test_greenhouse():
    raw = {"jobs": [{
        "id": 7001, "title": "Investment  Analyst ",
        "location": {"name": "New York, NY"},
        "departments": [{"name": "Finance"}, {"name": "Treasury"}],
        "first_published": "2026-11-03T22:30:00-05:00",
        "absolute_url": "https://boards.greenhouse.io/acme/jobs/7001",
    }]}
    rows = convert(raw, src("greenhouse", slug="acme"), DAY)
    check_columns(rows)
    assert rows == [{
        "posting_id": "acme:7001", "source": "acme", "source_id": "7001",
        "employer": "Acme Corp", "title": "Investment Analyst",
        "location": "New York, NY", "department": "Finance, Treasury",
        "posted_date": "2026-11-04",  # 22:30 at UTC-5 is the next day in UTC
        "url": "https://boards.greenhouse.io/acme/jobs/7001",
    }]


def test_greenhouse_missing_fields_are_empty():
    raw = {"jobs": [{"id": 1, "title": "Analyst", "absolute_url": "https://x/1"}]}
    row = convert(raw, src("greenhouse", slug="acme"), DAY)[0]
    assert row["location"] == "" and row["department"] == "" and row["posted_date"] == ""


def test_lever():
    raw = [{
        "id": "ab-12", "text": "Equity Research Associate",
        "categories": {"location": "London", "department": "Research", "team": "Equities"},
        "createdAt": 1793836800000,  # 2026-11-05 00:00 UTC
        "hostedUrl": "https://jobs.lever.co/acme/ab-12",
    }]
    rows = convert(raw, src("lever", slug="acme"), DAY)
    check_columns(rows)
    assert rows[0]["posting_id"] == "acme:ab-12"
    assert rows[0]["title"] == "Equity Research Associate"
    assert rows[0]["location"] == "London"
    assert rows[0]["department"] == "Research"
    assert rows[0]["posted_date"] == "2026-11-05"
    assert rows[0]["url"] == "https://jobs.lever.co/acme/ab-12"


def test_ashby_skips_unlisted():
    raw = {"jobs": [
        {"id": "u-1", "title": "Portfolio Analyst", "location": "Remote", "department": "Finance",
         "publishedAt": "2026-11-01T12:00:00.000+00:00", "jobUrl": "https://jobs.ashbyhq.com/acme/u-1",
         "isListed": True},
        {"id": "u-2", "title": "Hidden", "isListed": False},
    ]}
    rows = convert(raw, src("ashby", slug="acme"), DAY)
    check_columns(rows)
    assert [r["source_id"] for r in rows] == ["u-1"]
    assert rows[0]["department"] == "Finance"
    assert rows[0]["posted_date"] == "2026-11-01"
    assert rows[0]["url"] == "https://jobs.ashbyhq.com/acme/u-1"


def test_smartrecruiters():
    raw = {"totalFound": 1, "content": [{
        "id": "744000", "name": "Treasury Analyst",
        "location": {"city": "Dallas", "region": "TX", "country": "us"},
        "department": {"label": "Finance"},
        "releasedDate": "2026-10-30T08:00:00.000Z",
    }]}
    rows = convert(raw, src("smartrecruiters", company_id="AcmeCo"), DAY)
    check_columns(rows)
    assert rows[0]["posting_id"] == "acme:744000"
    assert rows[0]["location"] == "Dallas, TX, US"
    assert rows[0]["department"] == "Finance"
    assert rows[0]["posted_date"] == "2026-10-30"
    assert rows[0]["url"] == "https://jobs.smartrecruiters.com/AcmeCo/744000"


def test_workday():
    raw = {"total": 2, "jobPostings": [
        {"title": "Investment Banking Analyst", "locationsText": "2 Locations",
         "externalPath": "/job/Charlotte/Investment-Banking-Analyst_R-123", "postedOn": "Posted 3 Days Ago"},
        {"title": "Old Job", "locationsText": "Chicago",
         "externalPath": "/job/Chicago/Old-Job_R-9", "postedOn": "Posted 30+ Days Ago"},
    ]}
    source = src("workday", host="acme.wd1.myworkdayjobs.com", tenant="acme", site="Careers")
    rows = convert(raw, source, DAY)
    check_columns(rows)
    assert rows[0]["posting_id"] == "acme:R-123"
    assert rows[0]["location"] == "Charlotte (+1 more)"  # primary city from the address
    assert rows[0]["department"] == ""  # Workday's list does not provide it
    assert rows[0]["posted_date"] == "2026-11-07"
    assert rows[0]["url"] == (
        "https://acme.wd1.myworkdayjobs.com/en-US/Careers/job/Charlotte/Investment-Banking-Analyst_R-123"
    )
    assert rows[1]["posted_date"] == ""  # "30+ days ago" has no exact date


def test_workday_uses_full_location_list_when_saved():
    raw = {"total": 1, "jobPostings": [
        {"title": "Restructuring Analyst", "locationsText": "3 Locations",
         "externalPath": "/job/New-York-NY/Restructuring-Analyst_R-7", "postedOn": "Posted Today"},
    ], "locations": {"/job/New-York-NY/Restructuring-Analyst_R-7": ["New York, NY", "Chicago, IL", "Charlotte, NC"]}}
    source = src("workday", host="acme.wd1.myworkdayjobs.com", tenant="acme", site="Careers")
    rows = convert(raw, source, DAY)
    assert rows[0]["location"] == "New York, NY; Chicago, IL; Charlotte, NC"


def test_oracle():
    raw = {"TotalJobsCount": 1, "requisitionList": [{
        "Id": "210587260", "Title": "Investment Banking - Analyst", "PostedDate": "2026-11-07",
        "PrimaryLocation": "New York, NY, United States", "JobFunction": "Investment Banking",
        "JobFamily": "Banking",
    }]}
    source = src("oracle", host="acme.fa.oraclecloud.com", site="CX_1001")
    rows = convert(raw, source, DAY)
    check_columns(rows)
    assert rows[0]["posting_id"] == "acme:210587260"
    assert rows[0]["title"] == "Investment Banking - Analyst"
    assert rows[0]["location"] == "New York, NY, United States"
    assert rows[0]["department"] == "Investment Banking"
    assert rows[0]["posted_date"] == "2026-11-07"
    assert rows[0]["url"] == "https://acme.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210587260"


def test_goldman_adds_level_to_title():
    raw = {"totalCount": 2, "items": [
        {"roleId": "188640_GS_EARLY_CAREER", "jobTitle": "Global Banking & Markets, Investment Banking",
         "corporateTitle": "Analyst", "division": "Global Banking & Markets",
         "locations": [{"primary": True, "city": "Dallas", "state": "TX", "country": "United States"},
                       {"primary": False, "city": "New York", "state": "NY", "country": "United States"}],
         "externalSource": {"sourceId": "188640"}},
        {"roleId": "9_GS", "jobTitle": "Equity Research Associate", "corporateTitle": "Associate",
         "locations": [], "externalSource": {"sourceId": "9"}},
    ]}
    rows = convert(raw, src("goldman"), DAY)
    check_columns(rows)
    assert rows[0]["posting_id"] == "acme:188640_GS_EARLY_CAREER"
    assert rows[0]["title"] == "Global Banking & Markets, Investment Banking - Analyst"
    assert rows[0]["location"] == "Dallas, TX, United States; New York, NY, United States"
    assert rows[0]["department"] == "Global Banking & Markets"
    assert rows[0]["posted_date"] == ""  # not provided
    assert rows[0]["url"] == "https://higher.gs.com/roles/188640"
    assert rows[1]["title"] == "Equity Research Associate"  # level already in the title
    assert rows[1]["location"] == ""


def test_workday_posted_date_words():
    assert workday_posted_date("Posted Today", DAY) == "2026-11-10"
    assert workday_posted_date("Posted Yesterday", DAY) == "2026-11-09"
    assert workday_posted_date("", DAY) == ""


def test_convert_drops_duplicates_and_missing_ids():
    raw = {"jobs": [
        {"id": 1, "title": "A", "absolute_url": "u"},
        {"id": 1, "title": "A again", "absolute_url": "u"},
        {"title": "No id", "absolute_url": "u"},
    ]}
    rows = convert(raw, src("greenhouse", slug="acme"), DAY)
    assert [r["posting_id"] for r in rows] == ["acme:1"]


def test_workable():
    raw = {"name": "Acme", "jobs": [{
        "title": "Investment Banking Analyst", "shortcode": "ABC123", "department": "Investment Banking",
        "url": "https://apply.workable.com/j/ABC123", "published_on": "2026-11-05",
        "country": "United States", "city": "Dallas", "state": "Texas",
    }]}
    row = convert(raw, src("workable", slug="acme"), DAY)[0]
    assert row["posting_id"] == "acme:ABC123" and row["location"] == "Dallas, Texas, United States"
    assert row["posted_date"] == "2026-11-05" and row["url"] == "https://apply.workable.com/j/ABC123"


def test_breezy():
    raw = [{"id": "p1", "name": "Analyst", "published_date": "2026-11-05T10:00:00.000Z",
            "url": "https://acme.breezy.hr/p/p1", "location": {"name": "Kansas City, MO"}, "department": "M&A"}]
    row = convert(raw, src("breezy", slug="acme"), DAY)[0]
    assert row["title"] == "Analyst" and row["location"] == "Kansas City, MO"
    assert row["posted_date"] == "2026-11-05"


def test_ultipro():
    raw = {"opportunities": [{
        "Id": "g-1", "Title": "Analyst", "JobCategoryName": "Lending", "PostedDate": "2026-11-05T10:00:00Z",
        "Locations": [{"Address": {"City": "Dallas", "State": {"Code": "TX"}}}, {"Address": {"City": "Houston", "State": {"Code": "TX"}}}],
    }]}
    row = convert(raw, src("ultipro", host="recruiting2.ultipro.com", company="ACM", board="b"), DAY)[0]
    assert row["location"] == "Dallas, TX; Houston, TX" and row["department"] == "Lending"
    assert row["url"].endswith("/ACM/JobBoard/b/OpportunityDetail?opportunityId=g-1")


def test_adp():
    raw = {"jobRequisitions": [{
        "itemID": "9_1", "requisitionTitle": "Credit Analyst I", "postingDate": "2026-11-05T08:04Z", "externalJobID": "77",
        "requisitionLocations": [{"address": {"cityName": "Houston", "countrySubdivisionLevel1": {"codeValue": "TX"}}}],
    }]}
    row = convert(raw, src("adp", cid="c", cc_id="d"), DAY)[0]
    assert row["location"] == "Houston, TX" and row["posted_date"] == "2026-11-05"
    assert row["url"].endswith("&jobId=77")


def test_paylocity():
    raw = {"Jobs": [{"JobId": 5, "JobTitle": "Credit Analyst", "PublishedDate": "2026-11-05T10:00:00-06:00",
                     "JobLocation": {"City": "Olathe", "State": "KS"}}]}
    row = convert(raw, src("paylocity", board="b"), DAY)[0]
    assert row["location"] == "Olathe, KS" and row["url"].endswith("/Details/5")


def test_phenom():
    raw = {"jobs": [{"jobId": "38846", "title": "Credit Analyst", "postedDate": "2026-11-05T00:00:00.000+0000",
                     "cityState": "Kansas City, Missouri", "multi_location": ["Kansas City, Missouri, 64105"]}]}
    row = convert(raw, src("phenom", host="careers.acme.com"), DAY)[0]
    assert row["location"] == "Kansas City, Missouri" and row["url"] == "https://careers.acme.com/us/en/job/38846"


def test_successfactors():
    raw = {"items": [{"title": "Underwriter II (Commercial) (Plano, TX, US, 75023)",
                      "link": "https://jobs.acme.com/job/Plano-Underwriter/123/", "pubDate": "Thu, 05 Nov 2026 8:00:00 GMT"}]}
    row = convert(raw, src("successfactors", host="jobs.acme.com"), DAY)[0]
    assert row["title"] == "Underwriter II (Commercial)" and row["location"] == "Plano, TX, US, 75023"
    assert row["source_id"] == "123" and row["posted_date"] == "2026-11-05"

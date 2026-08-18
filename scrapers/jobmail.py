from urllib.parse import quote_plus, urljoin

import requests
from bs4 import BeautifulSoup

from .base import JobListing, filter_by_location

BASE_URL = "https://www.jobmail.co.za"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}


def search(query: str, location: str = "", limit: int = 20) -> list[JobListing]:
    url = f"{BASE_URL}/jobs?q={quote_plus(query)}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except requests.RequestException:
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    listings: list[JobListing] = []
    for card in soup.select("div.results-item"):
        title_a = card.select_one("a[id^='jobDetailUrl-']")
        if not title_a or not title_a.get("href"):
            continue
        title_h3 = title_a.select_one("h3")
        loc_div = card.select_one(".job-location")
        posted_div = card.select_one(".job-posted")
        company_span = card.select_one(".resault-company-name .recruiter, .resault-company-name .c-title")

        listings.append(
            JobListing(
                title=title_h3.get_text(strip=True) if title_h3 else title_a.get_text(strip=True),
                company=company_span.get_text(strip=True) if company_span else "Unknown",
                location=loc_div.get_text(strip=True) if loc_div else "",
                url=urljoin(BASE_URL, title_a["href"]),
                source="Job Mail",
                posted=posted_div.get_text(strip=True) if posted_div else "",
            )
        )

    listings = filter_by_location(listings, location)
    return listings[:limit]


def fetch_description(url: str) -> str:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except requests.RequestException:
        return ""
    soup = BeautifulSoup(resp.text, "html.parser")
    node = soup.select_one("[id^='pills-job-spec-'] .card-body")
    return node.get_text(" ", strip=True) if node else ""

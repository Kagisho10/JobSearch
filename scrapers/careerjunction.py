from urllib.parse import quote_plus, urljoin

import requests
from bs4 import BeautifulSoup

from .base import JobListing, filter_by_location

BASE_URL = "https://www.careerjunction.co.za"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}


def search(query: str, location: str = "", limit: int = 20) -> list[JobListing]:
    url = f"{BASE_URL}/jobs/results?keywords={quote_plus(query)}&PerPage=50"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except requests.RequestException:
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    listings: list[JobListing] = []
    for card in soup.select("div.module.job-result"):
        title_a = card.select_one(".job-result-title h2 a")
        if not title_a or not title_a.get("href"):
            continue
        company_a = card.select_one(".job-result-title h3 a")
        location_a = card.select_one(".job-overview li.location")
        salary_li = card.select_one(".job-overview li.salary")
        posted_li = card.select_one(".job-overview li.updated-time")

        listings.append(
            JobListing(
                title=title_a.get_text(strip=True),
                company=company_a.get_text(strip=True) if company_a else "Unknown",
                location=location_a.get_text(strip=True) if location_a else "",
                url=urljoin(BASE_URL, title_a["href"]),
                source="CareerJunction",
                salary=salary_li.get_text(strip=True) if salary_li else "",
                posted=posted_li.get_text(strip=True) if posted_li else "",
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
    node = soup.select_one(".job-details-description .job-details") or soup.select_one(
        ".job-details-description"
    )
    return node.get_text(" ", strip=True) if node else ""

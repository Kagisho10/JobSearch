import re

import requests
from bs4 import BeautifulSoup

from .base import JobListing, filter_by_location

API_URL = "https://remoteok.com/api"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JobSearchApp/1.0; +https://example.com)"}

_SPAM_NOTICE_RE = re.compile(r"Please mention the word.*?applying to show.*?\)\.", re.IGNORECASE | re.DOTALL)


def _clean_description(raw: str) -> str:
    text = BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)
    return _SPAM_NOTICE_RE.sub("", text).strip()


def search(query: str, location: str = "", limit: int = 20) -> list[JobListing]:
    try:
        resp = requests.get(API_URL, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError):
        return []

    query_terms = [t.lower() for t in query.split() if t]
    listings: list[JobListing] = []
    for entry in data:
        if "id" not in entry or "position" not in entry:
            continue  # first entry is a legal/meta record, not a job

        haystack = " ".join(
            [entry.get("position", ""), entry.get("company", ""), " ".join(entry.get("tags", []))]
        ).lower()
        if query_terms and not all(term in haystack for term in query_terms):
            continue

        salary_min = entry.get("salary_min")
        salary_max = entry.get("salary_max")
        salary = f"${salary_min:,} - ${salary_max:,}" if salary_min and salary_max else ""

        listings.append(
            JobListing(
                title=entry.get("position", "Untitled"),
                company=entry.get("company", "Unknown"),
                location=entry.get("location") or "Remote",
                url=entry.get("url", API_URL),
                source="RemoteOK",
                description=_clean_description(entry.get("description", "")),
                salary=salary,
                posted=(entry.get("date") or "")[:10],
            )
        )

    listings = filter_by_location(listings, location)
    return listings[:limit]

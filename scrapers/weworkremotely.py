import feedparser
import requests
from bs4 import BeautifulSoup

from .base import JobListing, filter_by_location

FEED_URL = "https://weworkremotely.com/remote-jobs.rss"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}


def search(query: str, location: str = "", limit: int = 20) -> list[JobListing]:
    try:
        # Fetch with requests (bundled certifi CA bundle) rather than letting
        # feedparser use urllib directly, which can fail local SSL verification.
        resp = requests.get(FEED_URL, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
    except Exception:
        return []

    query_terms = [t.lower() for t in query.split() if t]
    listings: list[JobListing] = []
    for entry in feed.entries:
        title = entry.get("title", "")
        summary_raw = entry.get("summary", "") or entry.get("description", "")
        haystack = (title + " " + summary_raw).lower()
        if query_terms and not all(term in haystack for term in query_terms):
            continue

        if ":" in title:
            company, position = title.split(":", 1)
            company, position = company.strip(), position.strip()
        else:
            company, position = "Unknown", title

        listings.append(
            JobListing(
                title=position,
                company=company,
                location=entry.get("region") or "Remote",
                url=entry.get("link", ""),
                source="We Work Remotely",
                description=BeautifulSoup(summary_raw, "html.parser").get_text(" ", strip=True)
                if summary_raw
                else "",
                posted=(entry.get("published", "") or "")[:16],
            )
        )

    listings = filter_by_location(listings, location)
    return listings[:limit]

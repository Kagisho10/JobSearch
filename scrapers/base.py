from dataclasses import dataclass


@dataclass
class JobListing:
    title: str
    company: str
    location: str
    url: str
    source: str
    description: str = ""
    salary: str = ""
    posted: str = ""
    is_deeplink: bool = False


def filter_by_location(listings: list[JobListing], location: str) -> list[JobListing]:
    """Client-side location filter. Sites have inconsistent/undocumented location
    query params, so we fetch by keyword only and narrow down here instead."""
    if not location:
        return listings
    needle = location.strip().lower()
    return [j for j in listings if needle in (j.location or "").lower()]

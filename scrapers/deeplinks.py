from urllib.parse import quote_plus

from .base import JobListing


def build_deeplinks(query: str, location: str = "") -> list[JobListing]:
    """Sites that block automated scraping (login walls, Cloudflare, etc.) get a
    pre-filled search link instead of scraped results — click through manually."""
    q = quote_plus(query)
    loc = quote_plus(location) if location else ""
    slug_dash = q.replace("+", "-")
    slug_plus = q

    sites = [
        ("LinkedIn", f"https://www.linkedin.com/jobs/search/?keywords={q}" + (f"&location={loc}" if loc else "")),
        ("Indeed", f"https://za.indeed.com/jobs?q={q}" + (f"&l={loc}" if loc else "")),
        ("PNet", f"https://www.pnet.co.za/jobs/{slug_dash}"),
        ("Careers24", f"https://www.careers24.com/jobs/kw-{slug_dash}/"),
        ("Gumtree Jobs", f"https://www.gumtree.co.za/s-jobs/{slug_plus}/v1c8p1"),
        ("Careers Portal", f"https://www.careersportal.co.za/?s={q}"),
        ("SA Youth", "https://www.sayouth.mobi/"),
        ("OfferZen", "https://www.offerzen.com/jobs"),
        ("Remote.co", f"https://remote.co/remote-jobs/search/?search_keywords={q}"),
        ("Upwork", f"https://www.upwork.com/nx/search/jobs/?q={q}"),
        ("Fiverr", f"https://www.fiverr.com/search/gigs?query={q}"),
    ]

    return [
        JobListing(
            title=f'Search "{query}" on {name}',
            company="",
            location=location,
            url=url,
            source=name,
            is_deeplink=True,
        )
        for name, url in sites
    ]

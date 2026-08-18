import concurrent.futures as cf

import streamlit as st

from matching.cv_parser import extract_text_from_pdf
from matching.skills import compare_skills, extract_skills
from scrapers import careerjunction, deeplinks, jobmail, remoteok, weworkremotely
from scrapers.base import JobListing

st.set_page_config(page_title="SA Job Search", page_icon="🧭", layout="wide")

SCRAPER_MODULES = {
    "CareerJunction": careerjunction,
    "Job Mail": jobmail,
    "RemoteOK": remoteok,
    "We Work Remotely": weworkremotely,
}

PROVINCES = [
    "Any",
    "Remote",
    "Gauteng",
    "Western Cape",
    "KwaZulu-Natal",
    "Eastern Cape",
    "Free State",
    "Limpopo",
    "Mpumalanga",
    "North West",
    "Northern Cape",
]


@st.cache_data(show_spinner=False, ttl=900)
def run_scraper(source_name: str, query: str, location: str, limit: int) -> list[JobListing]:
    module = SCRAPER_MODULES[source_name]
    try:
        return module.search(query, location, limit)
    except Exception:
        return []


@st.cache_data(show_spinner=False, ttl=900)
def fetch_full_description(source_name: str, url: str) -> str:
    module = SCRAPER_MODULES.get(source_name)
    if module and hasattr(module, "fetch_description"):
        try:
            return module.fetch_description(url)
        except Exception:
            return ""
    return ""


def ensure_descriptions(listings: list[JobListing]) -> None:
    """Fill in missing descriptions (CareerJunction/Job Mail need a detail-page
    fetch) concurrently, before rendering, so the UI doesn't stall per-card."""
    missing = [j for j in listings if not j.description]
    if not missing:
        return
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        future_map = {ex.submit(fetch_full_description, j.source, j.url): j for j in missing}
        for fut in cf.as_completed(future_map):
            job = future_map[fut]
            job.description = fut.result()


if "cv_text" not in st.session_state:
    st.session_state.cv_text = ""

st.title("🧭 SA Job Search")
st.caption(
    "Searches CareerJunction, Job Mail, RemoteOK, and We Work Remotely live, "
    "and shows how each role matches your CV."
)

with st.sidebar:
    st.header("Your CV")
    cv_file = st.file_uploader("Upload CV (PDF)", type=["pdf"])
    cv_pasted = st.text_area(
        "...or paste your CV / skills text",
        height=150,
        placeholder="Paste your CV text or a list of your skills here",
    )

    if cv_file is not None:
        st.session_state.cv_text = extract_text_from_pdf(cv_file.getvalue())
    elif cv_pasted.strip():
        st.session_state.cv_text = cv_pasted

    if st.session_state.cv_text:
        my_skills = sorted(extract_skills(st.session_state.cv_text))
        if my_skills:
            st.success(f"Detected {len(my_skills)} skills from your CV")
            st.write(", ".join(my_skills))
        else:
            st.warning("Couldn't detect known skills in your CV text — matching will be limited.")
    else:
        st.info("Upload or paste your CV to see personalized skill-match breakdowns per job.")

st.subheader("What job are you looking for?")
col1, col2 = st.columns([3, 1])
with col1:
    query = st.text_input("Job title / keywords", placeholder="e.g. Junior Python Developer")
with col2:
    location = st.selectbox("Location", PROVINCES)

results_per_source = st.slider("Results per site", 5, 30, 10)
search_clicked = st.button("Search jobs", type="primary")

if search_clicked:
    if not query.strip():
        st.error("Please enter a job title or keyword to search.")
    else:
        loc_arg = "" if location in ("Any", "Remote") else location

        with st.spinner("Searching CareerJunction, Job Mail, RemoteOK, and We Work Remotely..."):
            all_listings: list[JobListing] = []
            with cf.ThreadPoolExecutor(max_workers=4) as ex:
                futures = {
                    ex.submit(run_scraper, name, query, loc_arg, results_per_source): name
                    for name in SCRAPER_MODULES
                }
                for fut in cf.as_completed(futures):
                    all_listings.extend(fut.result())
            ensure_descriptions(all_listings)

        st.session_state.results = all_listings
        st.session_state.last_query = query
        st.session_state.deeplinks = deeplinks.build_deeplinks(query, loc_arg)

if "results" in st.session_state:
    listings = st.session_state.results
    st.subheader(f'Found {len(listings)} listings for "{st.session_state.get("last_query", "")}"')

    if not listings:
        st.info(
            "No listings matched from the live-scraped sites this time — try a broader "
            "keyword, or use the search links below."
        )

    for job in listings:
        with st.container(border=True):
            top_l, top_r = st.columns([5, 1])
            with top_l:
                st.markdown(f"### {job.title}")
                meta = " · ".join(filter(None, [job.company, job.location, job.salary, job.posted]))
                st.caption(f"{job.source}" + (f" · {meta}" if meta else ""))
            with top_r:
                st.link_button("Apply →", job.url, use_container_width=True)

            if st.session_state.cv_text:
                text_for_match = job.description or job.title
                match = compare_skills(st.session_state.cv_text, text_for_match)
                if match["job_skills"]:
                    pct = match["match_pct"] or 0
                    st.progress(pct / 100, text=f"Skill match: {pct}%")
                    mc1, mc2 = st.columns(2)
                    with mc1:
                        st.markdown("**✅ You have:**")
                        st.write(", ".join(match["matched"]) or "—")
                    with mc2:
                        st.markdown("**❌ You don't have:**")
                        st.write(", ".join(match["missing"]) or "—")

            with st.expander("Full description"):
                st.write(job.description or "No description available — view on the source site via Apply.")

    st.divider()
    st.subheader("More places to search")
    st.caption(
        "LinkedIn, Indeed, PNet, Careers24, Gumtree, Upwork, Fiverr and others block automated "
        "scraping, so here are direct pre-filled search links instead."
    )
    dl_listings = st.session_state.get("deeplinks", [])
    dl_cols = st.columns(4)
    for i, dl in enumerate(dl_listings):
        with dl_cols[i % 4]:
            st.link_button(dl.source, dl.url, use_container_width=True)

"""
Scrapes LinkedIn Jobs via the public guest API — no login or extra packages needed.

LinkedIn's guest job search endpoint returns results without authentication.
We fetch the listing page first, then fetch each job's description individually.
"""

import hashlib
import logging
import re
import time

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

_SEARCH_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
_DETAIL_URL = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{}"
_GEO_IDS = {
    "Dubai, United Arab Emirates": "106204383",
    "Germany": "101282230",
}


def search_linkedin_glassdoor(
    query: str,
    location: str = "Dubai, United Arab Emirates",
    geo_id: str = "106204383",
    hours_old: int = 168,       # 7 days
    results_per_site: int = 15,
) -> list[dict]:
    """
    Search LinkedIn for *query* and return job dicts in the same format
    as scraper.py so they flow into the shared pipeline unchanged.
    """
    params = {
        "keywords": query,
        "location": location,
        "geoId": geo_id,
        "start": 0,
        "f_TPR": f"r{hours_old * 3600}",
    }

    try:
        resp = requests.get(_SEARCH_URL, params=params, headers=_HEADERS, timeout=15)
    except Exception as e:
        logger.warning(f"  LinkedIn connection error for '{query}': {e}")
        return []

    if resp.status_code != 200:
        logger.warning(f"  LinkedIn returned {resp.status_code} for '{query}'")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    cards = soup.find_all("li")

    jobs = []
    for card in cards[:results_per_site]:
        title_el  = card.find("h3", class_="base-search-card__title")
        company_el = card.find("h4", class_="base-search-card__subtitle")
        loc_el    = card.find("span", class_="job-search-card__location")
        link_el   = card.find("a", class_="base-card__full-link")
        time_el   = card.find("time")

        if not title_el or not company_el or not link_el:
            continue

        title   = title_el.get_text(strip=True)
        company = company_el.get_text(strip=True)
        url     = link_el.get("href", "").split("?")[0]

        # Extract numeric job ID from URL to fetch description
        id_match = re.search(r"/jobs/view/(\d+)", url)
        description = _fetch_description(id_match.group(1)) if id_match else ""
        if description:
            time.sleep(0.5)  # polite pacing between description fetches

        job_id = hashlib.md5(f"{title}{company}".encode()).hexdigest()

        jobs.append({
            "id": job_id,
            "title": title,
            "company": company,
            "location": loc_el.get_text(strip=True) if loc_el else location,
            "description": description,
            "salary": "Not specified",
            "date_posted": time_el.get("datetime", "") if time_el else "",
            "source": "LinkedIn",
            "url": url,
            "all_apply_options": [{"site": "LinkedIn", "link": url}],
        })

    logger.info(f"  LinkedIn: {len(jobs)} jobs for '{query}'")
    return jobs


def _fetch_description(linkedin_job_id: str) -> str:
    """Fetch the full job description from LinkedIn's guest job detail endpoint."""
    try:
        resp = requests.get(
            _DETAIL_URL.format(linkedin_job_id),
            headers=_HEADERS,
            timeout=10,
        )
        if resp.status_code != 200:
            return ""
        soup = BeautifulSoup(resp.text, "lxml")
        el = soup.find("div", class_="show-more-less-html__markup")
        return el.get_text(separator="\n", strip=True) if el else ""
    except Exception:
        return ""

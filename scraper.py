"""
Job scraper — uses SerpAPI's Google Jobs engine.

Google Jobs aggregates from LinkedIn, Bayt, Indeed, GulfTalent, Naukrigulf, etc.
and returns the REAL apply links from each source — not fabricated ones.
This is the safest way to get working URLs for UAE/MENA job boards.
"""

import hashlib
import logging
import time
from typing import Optional

import requests

logger = logging.getLogger(__name__)

_SERPAPI_BASE = "https://serpapi.com/search.json"


def search_jobs(
    query: str,
    api_key: str,
    location_suffix: str = "Dubai UAE",
    gl: str = "ae",
    num_results: int = 10,
) -> list[dict]:
    """
    Search Google Jobs via SerpAPI and return a list of job dicts.
    Each dict contains only real data — no constructed or guessed fields.
    """
    # Note: google_jobs engine does not support the `location` param — use gl + query
    params = {
        "engine": "google_jobs",
        "q": f"{query} {location_suffix}",
        "gl": gl,
        "hl": "en",
        "api_key": api_key,
    }

    try:
        resp = requests.get(_SERPAPI_BASE, params=params, timeout=20)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        logger.error(f"SerpAPI request failed for '{query}': {e}")
        return []

    jobs = []
    for item in data.get("jobs_results", []):
        apply_options = item.get("apply_options", [])

        # Pick the first valid direct apply link (not a Google redirect)
        best_url = ""
        best_source = ""
        for opt in apply_options:
            link = opt.get("link", "")
            # Prefer links that are direct job board URLs, not Google's own redirect
            if link and "google.com" not in link:
                best_url = link
                best_source = opt.get("title", "")
                break
        # Fall back to Google's link if nothing better
        if not best_url and apply_options:
            best_url = apply_options[0].get("link", "")
            best_source = apply_options[0].get("title", "")

        extensions = item.get("detected_extensions", {})
        salary = (
            extensions.get("salary")
            or extensions.get("salary_range")
            or _find_salary_in_description(item.get("description", ""))
        )

        # Stable ID: hash of title + company so duplicates across queries collapse
        job_id = hashlib.md5(
            f"{item.get('title', '')}{item.get('company_name', '')}".encode()
        ).hexdigest()

        jobs.append(
            {
                "id": job_id,
                "title": item.get("title", ""),
                "company": item.get("company_name", ""),
                "location": item.get("location", ""),
                "description": item.get("description", ""),
                "salary": salary or "Not specified",
                "date_posted": extensions.get("posted_at", ""),
                "source": best_source,
                "url": best_url,
                # Store all apply options so the Excel can show alternatives
                "all_apply_options": [
                    {"site": o.get("title", ""), "link": o.get("link", "")}
                    for o in apply_options
                ],
            }
        )

    logger.info(f"  Found {len(jobs)} jobs for query: {query}")
    return jobs


def _find_salary_in_description(description: str) -> Optional[str]:
    """
    Very simple salary extraction — looks for AED / USD amounts in description.
    Returns the first match or None.
    """
    import re

    patterns = [
        r"AED[\s]?[\d,]+(?:\s*[-–]\s*AED[\s]?[\d,]+)?",
        r"USD[\s]?[\d,]+(?:\s*[-–]\s*USD[\s]?[\d,]+)?",
        r"\$[\d,]+(?:\s*[-–]\s*\$[\d,]+)?",
        r"[\d,]+\s*(?:AED|USD|dhs?|dirhams?)\b",
    ]
    for p in patterns:
        m = re.search(p, description, re.IGNORECASE)
        if m:
            return m.group(0).strip()
    return None

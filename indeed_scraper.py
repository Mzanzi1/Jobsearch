"""
Indeed UAE job scraper.

Uses ae.indeed.com — authenticates via email/password if credentials are provided,
falls back to guest search if login fails or credentials are absent.
"""

import hashlib
import logging
import re
import time

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_BASE = "https://ae.indeed.com"
_LOGIN_URL = f"{_BASE}/account/login"
_SEARCH_URL = f"{_BASE}/jobs"

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": _BASE,
}

_session: object = None


def _get_session(email: str, password: str) -> requests.Session:
    global _session
    if _session is not None:
        return _session

    s = requests.Session()
    s.headers.update(_HEADERS)

    if not email or not password:
        _session = s
        return s

    try:
        resp = s.get(_LOGIN_URL, timeout=15)
        soup = BeautifulSoup(resp.text, "lxml")

        # Extract hidden fields (CSRF, session token etc.)
        form = soup.find("form")
        data = {}
        if form:
            for inp in form.find_all("input", type=["hidden", "email", "password"]):
                name = inp.get("name", "")
                val = inp.get("value", "")
                if name:
                    data[name] = val

        data["__email"] = email
        data["__password"] = password
        # Common field names Indeed uses
        for key in ["email", "login-email-input"]:
            if key in data or not data:
                data[key] = email
        for key in ["password", "login-password-input"]:
            if key in data or not data:
                data[key] = password

        action = form.get("action", _LOGIN_URL) if form else _LOGIN_URL
        if not action.startswith("http"):
            action = _BASE + action

        login_resp = s.post(action, data=data, timeout=15, allow_redirects=True)

        if any(kw in login_resp.text.lower() for kw in ["sign out", "my jobs", "account settings"]):
            logger.info("Indeed: authenticated successfully")
        else:
            logger.warning("Indeed: login may have failed — continuing as guest")

    except Exception as e:
        logger.warning(f"Indeed: login error ({e}) — continuing as guest")

    _session = s
    return s


def search_indeed(
    query: str,
    email: str = "",
    password: str = "",
    location: str = "Dubai",
    days_old: int = 7,
    results: int = 15,
) -> list[dict]:
    s = _get_session(email, password)
    params = {
        "q": query,
        "l": location,
        "fromage": days_old,
        "limit": results,
        "sort": "date",
    }

    try:
        resp = s.get(_SEARCH_URL, params=params, timeout=15)
        if resp.status_code != 200:
            logger.warning(f"Indeed: {resp.status_code} for '{query}'")
            return []
    except Exception as e:
        logger.warning(f"Indeed: request failed for '{query}': {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")

    # Indeed renders job cards with data-jk attribute (job key)
    cards = soup.find_all("div", attrs={"data-jk": True})
    if not cards:
        # Fallback: try li tags with class containing "job"
        cards = soup.find_all("li", class_=re.compile(r"job_seen_beacon|result", re.I))

    jobs = []
    for card in cards[:results]:
        try:
            title_el = card.find(["h2", "a"], class_=re.compile(r"jobTitle|title", re.I))
            if not title_el:
                title_el = card.find("a", attrs={"data-jk": True}) or card.find("h2")
            company_el = card.find(class_=re.compile(r"companyName|company", re.I))
            loc_el = card.find(class_=re.compile(r"companyLocation|location", re.I))
            salary_el = card.find(class_=re.compile(r"salary|compensation", re.I))
            date_el = card.find(class_=re.compile(r"date|posted", re.I))

            title = title_el.get_text(strip=True) if title_el else ""
            if not title:
                continue

            company = company_el.get_text(strip=True) if company_el else ""
            loc = loc_el.get_text(strip=True) if loc_el else location
            salary = salary_el.get_text(strip=True) if salary_el else "Not specified"
            date_posted = date_el.get_text(strip=True) if date_el else ""

            jk = card.get("data-jk", "")
            url = f"{_BASE}/viewjob?jk={jk}" if jk else ""

            # Fetch description for better Claude matching
            description = ""
            if jk:
                description = _fetch_description(s, jk)
                time.sleep(0.5)

            job_id = hashlib.md5(f"{title}{company}".encode()).hexdigest()
            jobs.append({
                "id": job_id,
                "title": title,
                "company": company,
                "location": loc,
                "description": description,
                "salary": salary,
                "date_posted": date_posted,
                "source": "Indeed",
                "url": url,
                "all_apply_options": [{"site": "Indeed", "link": url}],
            })
        except Exception:
            continue

    logger.info(f"  Indeed: {len(jobs)} jobs for '{query}'")
    return jobs


def _fetch_description(session: requests.Session, jk: str) -> str:
    try:
        resp = session.get(f"{_BASE}/viewjob?jk={jk}", timeout=10)
        soup = BeautifulSoup(resp.text, "lxml")
        el = soup.find(id="jobDescriptionText") or soup.find(class_=re.compile(r"jobDescriptionText|job-desc", re.I))
        return el.get_text(separator="\n", strip=True)[:3000] if el else ""
    except Exception:
        return ""

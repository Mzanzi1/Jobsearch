"""
Naukrigulf job scraper — naukrigulf.com

Authenticates via email/password session; falls back to guest if login fails.
"""

import hashlib
import logging
import re
import time

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_BASE = "https://www.naukrigulf.com"
_LOGIN_URL = f"{_BASE}/mnj/user/login"
_SEARCH_URL = f"{_BASE}/jobs"

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "X-Requested-With": "XMLHttpRequest",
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
        # Naukrigulf uses a JSON login endpoint
        login_data = {
            "emailId": email,
            "password": password,
            "rememberMe": "false",
        }

        # Try JSON API login first
        s.headers["Content-Type"] = "application/json"
        s.headers["Accept"] = "application/json"
        import json
        resp = s.post(_LOGIN_URL, data=json.dumps(login_data), timeout=15, allow_redirects=True)
        s.headers.pop("Content-Type", None)
        s.headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"

        if resp.status_code == 200:
            try:
                result = resp.json()
                if result.get("status") == "SUCCESS" or "token" in str(result).lower():
                    logger.info("Naukrigulf: authenticated successfully")
                    _session = s
                    return s
            except Exception:
                pass

        # Fallback: form-based login
        page = s.get(f"{_BASE}/login", timeout=15)
        soup = BeautifulSoup(page.text, "lxml")
        form_data = {}
        form = soup.find("form")
        if form:
            for inp in form.find_all("input"):
                name = inp.get("name", "")
                if name:
                    form_data[name] = inp.get("value", "")
        form_data["emailId"] = email
        form_data["password"] = password

        resp2 = s.post(f"{_BASE}/login", data=form_data, timeout=15, allow_redirects=True)
        if any(kw in resp2.text.lower() for kw in ["logout", "my profile", "sign out", "dashboard"]):
            logger.info("Naukrigulf: authenticated via form login")
        else:
            logger.warning("Naukrigulf: login may have failed — continuing as guest")

    except Exception as e:
        logger.warning(f"Naukrigulf: login error ({e}) — continuing as guest")

    _session = s
    return s


def search_naukrigulf(
    query: str,
    email: str = "",
    password: str = "",
    location: str = "UAE",
    days_old: int = 7,
    results: int = 15,
) -> list[dict]:
    s = _get_session(email, password)

    # Naukrigulf search URL: /jobs?keyword=QUERY&location=UAE&experience=0-30
    params = {
        "keyword": query,
        "location": location,
        "jobAge": days_old,
    }

    try:
        resp = s.get(_SEARCH_URL, params=params, timeout=15)
        if resp.status_code != 200:
            logger.warning(f"Naukrigulf: {resp.status_code} for '{query}'")
            return []
    except Exception as e:
        logger.warning(f"Naukrigulf: request failed for '{query}': {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")

    # Naukrigulf job cards
    cards = (
        soup.find_all("div", class_=re.compile(r"job[-_]?tu|srp[-_]?tuple|job[-_]?listing|job[-_]?card", re.I))
        or soup.find_all("article", class_=re.compile(r"job|listing", re.I))
        or soup.find_all("li", class_=re.compile(r"job|listing", re.I))
    )

    jobs = []
    for card in cards[:results]:
        try:
            title_el = (
                card.find(["h2", "h3", "a"], class_=re.compile(r"title|designation|job[-_]?title", re.I))
                or card.find(["h2", "h3"])
            )
            company_el = card.find(class_=re.compile(r"company|org|employer", re.I))
            loc_el = card.find(class_=re.compile(r"location|city|country", re.I))
            salary_el = card.find(class_=re.compile(r"salary|package|compensation", re.I))
            link_el = card.find("a", href=re.compile(r"/jobs?/|/job-detail", re.I)) or card.find("a", href=True)
            date_el = card.find(class_=re.compile(r"date|posted|time|fresh", re.I))

            title = title_el.get_text(strip=True) if title_el else ""
            if not title:
                continue

            company = company_el.get_text(strip=True) if company_el else ""
            loc = loc_el.get_text(strip=True) if loc_el else location
            salary = salary_el.get_text(strip=True) if salary_el else "Not specified"
            date_posted = date_el.get_text(strip=True) if date_el else ""

            url = ""
            if link_el:
                href = link_el.get("href", "")
                url = href if href.startswith("http") else _BASE + href

            description = _fetch_description(s, url) if url else ""
            if description:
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
                "source": "Naukrigulf",
                "url": url,
                "all_apply_options": [{"site": "Naukrigulf", "link": url}],
            })
        except Exception:
            continue

    logger.info(f"  Naukrigulf: {len(jobs)} jobs for '{query}'")
    return jobs


def _fetch_description(session: requests.Session, url: str) -> str:
    try:
        resp = session.get(url, timeout=10)
        soup = BeautifulSoup(resp.text, "lxml")
        el = (
            soup.find(class_=re.compile(r"job[-_]?desc|description|jd[-_]?detail", re.I))
            or soup.find("div", id=re.compile(r"desc|detail|jd", re.I))
        )
        return el.get_text(separator="\n", strip=True)[:3000] if el else ""
    except Exception:
        return ""

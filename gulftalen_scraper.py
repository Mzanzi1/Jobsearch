"""
GulfTalent job scraper — gulftalen.com

Authenticates via email/password session; falls back to guest if login fails.
"""

import hashlib
import logging
import re
import time

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_BASE = "https://www.gulftalent.com"
_LOGIN_URL = f"{_BASE}/user/login"
_SEARCH_URL = f"{_BASE}/jobs/list/"

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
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

        # Extract all hidden fields (CSRF etc.)
        data = {}
        form = soup.find("form", attrs={"action": re.compile(r"login", re.I)}) or soup.find("form")
        if form:
            for inp in form.find_all("input"):
                name = inp.get("name", "")
                if name:
                    data[name] = inp.get("value", "")

        # Set credentials — GulfTalent uses email/password field names
        data["email"] = email
        data["password"] = password

        action = _LOGIN_URL
        if form:
            a = form.get("action", "")
            action = (_BASE + a) if a and not a.startswith("http") else (a or _LOGIN_URL)

        s.headers["Referer"] = _LOGIN_URL
        resp = s.post(action, data=data, timeout=15, allow_redirects=True)

        if any(kw in resp.text.lower() for kw in ["logout", "my profile", "saved jobs", "sign out"]):
            logger.info("GulfTalent: authenticated successfully")
        else:
            logger.warning("GulfTalent: login may have failed — continuing as guest")

    except Exception as e:
        logger.warning(f"GulfTalent: login error ({e}) — continuing as guest")

    _session = s
    return s


def search_gulftalen(
    query: str,
    email: str = "",
    password: str = "",
    location: str = "UAE",
    results: int = 15,
) -> list[dict]:
    s = _get_session(email, password)

    params = {
        "query": query,
        "country": "ae",
    }

    try:
        resp = s.get(_SEARCH_URL, params=params, timeout=15)
        if resp.status_code != 200:
            logger.warning(f"GulfTalent: {resp.status_code} for '{query}'")
            return []
    except Exception as e:
        logger.warning(f"GulfTalent: request failed for '{query}': {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")

    # GulfTalent wraps each listing in a div with class "vacancy" or similar
    cards = (
        soup.find_all("div", class_=re.compile(r"vacancy|job[-_]?card|position[-_]?item", re.I))
        or soup.find_all("li", class_=re.compile(r"vacancy|job[-_]?item|listing", re.I))
        or soup.find_all("article")
    )

    jobs = []
    for card in cards[:results]:
        try:
            title_el = (
                card.find(["h2", "h3"], class_=re.compile(r"title|position|role", re.I))
                or card.find("a", class_=re.compile(r"title|position|job", re.I))
                or card.find(["h2", "h3"])
            )
            company_el = card.find(class_=re.compile(r"company|employer|org[-_]?name", re.I))
            loc_el = card.find(class_=re.compile(r"location|city|country", re.I))
            salary_el = card.find(class_=re.compile(r"salary|compensation|package", re.I))
            link_el = card.find("a", href=re.compile(r"/job[s]?/", re.I)) or card.find("a", href=True)
            date_el = card.find(class_=re.compile(r"date|posted|time", re.I))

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

            # Fetch description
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
                "source": "GulfTalent",
                "url": url,
                "all_apply_options": [{"site": "GulfTalent", "link": url}],
            })
        except Exception:
            continue

    logger.info(f"  GulfTalent: {len(jobs)} jobs for '{query}'")
    return jobs


def _fetch_description(session: requests.Session, url: str) -> str:
    try:
        resp = session.get(url, timeout=10)
        soup = BeautifulSoup(resp.text, "lxml")
        el = (
            soup.find(class_=re.compile(r"job[-_]?desc|description|detail[-_]?body", re.I))
            or soup.find("div", id=re.compile(r"desc|detail", re.I))
        )
        return el.get_text(separator="\n", strip=True)[:3000] if el else ""
    except Exception:
        return ""

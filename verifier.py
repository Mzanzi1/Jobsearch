"""
Link verifier — the core solution to the bad-link problem.

WHY THIS MATTERS
----------------
AI models and some scrapers fabricate or construct job URLs that look plausible
but point to a completely different job (or a 404). The user noticed:
  Expected: "Head of Product Operations – Mobile Devices"
  Actual page: a psychiatrist job listing

This module verifies every link BEFORE it goes into the Excel file by:
  1. Making a real HTTP GET and following all redirects
  2. Comparing the final URL against the original
  3. Checking how many words from the expected job title appear on the page
  4. Returning a human-readable verdict so the Excel shows exactly why a link passed/failed
"""

import logging
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# Words to ignore when doing title matching
_STOP_WORDS = {
    "of", "the", "and", "a", "an", "in", "at", "for", "to",
    "on", "with", "is", "are", "be", "as", "by", "or",
}


def verify_job_link(url: str, expected_title: str, timeout: int = 15) -> dict:
    """
    Verify that *url* actually leads to a page about *expected_title*.

    Returns a dict:
        is_valid       bool   — True only if content matches well enough
        final_url      str    — URL after all redirects
        page_title     str    — <title> tag content of the landed page
        match_score    float  — 0.0–1.0, fraction of title words found on page
        reason         str    — human-readable explanation (goes into Excel)
    """
    result = {
        "is_valid": False,
        "final_url": url,
        "page_title": "",
        "match_score": 0.0,
        "reason": "",
    }

    if not url or not url.startswith("http"):
        result["reason"] = "No valid URL provided"
        return result

    try:
        resp = requests.get(
            url,
            headers=_HEADERS,
            timeout=timeout,
            allow_redirects=True,
        )
        result["final_url"] = resp.url

        if resp.status_code == 404:
            result["reason"] = "404 – page not found"
            return result

        if resp.status_code != 200:
            result["reason"] = f"HTTP {resp.status_code}"
            return result

        soup = BeautifulSoup(resp.content, "lxml")

        title_tag = soup.find("title")
        result["page_title"] = title_tag.get_text(strip=True) if title_tag else ""

        page_text = soup.get_text(separator=" ").lower()

        # Meaningful words from the expected job title
        title_words = [
            w.lower()
            for w in expected_title.split()
            if len(w) > 2 and w.lower() not in _STOP_WORDS
        ]

        if not title_words:
            result["reason"] = "Could not extract words from expected title"
            return result

        matched = sum(1 for w in title_words if w in page_text)
        score = matched / len(title_words)
        result["match_score"] = round(score, 2)

        redirected = resp.url.rstrip("/") != url.rstrip("/")

        if score >= 0.6:
            result["is_valid"] = True
            suffix = " (redirected)" if redirected else ""
            result["reason"] = f"Verified – {int(score * 100)}% title match{suffix}"
        else:
            result["is_valid"] = False
            result["reason"] = (
                f"MISMATCH – only {int(score * 100)}% of title words found on page. "
                f"Page title: \"{result['page_title'][:80]}\""
            )
            if redirected:
                result["reason"] += f" | Redirected to: {resp.url}"

        return result

    except requests.Timeout:
        result["reason"] = "Timed out"
        return result
    except requests.ConnectionError as e:
        result["reason"] = f"Connection error: {e}"
        return result
    except Exception as e:
        result["reason"] = f"Verification error: {e}"
        return result

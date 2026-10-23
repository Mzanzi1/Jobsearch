"""
Job Agent — main entry point.

Run once:   python main.py
Scheduled:  python main.py --schedule   (runs daily at 08:00 Dubai time)
"""

import argparse
import logging
import time
from datetime import datetime

import anthropic
from apscheduler.schedulers.blocking import BlockingScheduler

from config import (
    ANTHROPIC_API_KEY, DB_PATH, GMAIL_APP_PASSWORD, OUTPUT_DIR, PROFILE, SERPAPI_KEY, SERPAPI_QUERIES_PER_RUN,
    INDEED_EMAIL, INDEED_PASSWORD, GULFTALEN_EMAIL, GULFTALEN_PASSWORD, NAUKRIGULF_EMAIL, NAUKRIGULF_PASSWORD,
)
from emailer import send_results
from database import JobDatabase
from exporter import export_to_excel
from linkedin_glassdoor_scraper import search_linkedin_glassdoor
from matcher import match_job_to_profile
from query_generator import generate_queries
from filters import link_is_dead, requires_arabic
from gulftalen_scraper import search_gulftalen
from indeed_scraper import search_indeed
from naukrigulf_scraper import search_naukrigulf
from resume import generate_latex_cover_letter, generate_latex_resume
from scraper import search_jobs
from verifier import verify_job_link

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.FileHandler("job_agent.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

db = JobDatabase(DB_PATH)
claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Per-query SerpAPI targeting: Gordon is open to UAE, Saudi Arabia, and Qatar.
# Google Jobs (via SerpAPI) has no location param — only a country-bias `gl` code
# plus free-text appended to the query, so we infer the target market from the
# query text itself rather than always forcing "Dubai UAE" onto every search.
_SERPAPI_MARKETS = [
    (("saudi arabia", "riyadh", "jeddah", "ksa"), "sa", "Saudi Arabia"),
    (("qatar", "doha"), "qa", "Qatar"),
]


def _serpapi_location_for(query: str) -> tuple[str, str]:
    q = query.lower()
    for keywords, gl, suffix in _SERPAPI_MARKETS:
        if any(kw in q for kw in keywords):
            return gl, suffix
    return "ae", "Dubai UAE"


def run_scan():
    logger.info(f"=== Job scan started {datetime.now().strftime('%Y-%m-%d %H:%M')} ===")
    logger.info(f"Jobs already seen in database: {db.count()}")

    new_jobs: list[dict] = []

    queries = generate_queries(claude, location="UAE, Saudi Arabia, and Qatar")
    for i, query in enumerate(queries):
        logger.info(f"Searching: '{query}'")
        gl, location_suffix = _serpapi_location_for(query)
        serpapi_results = (
            search_jobs(query, SERPAPI_KEY, location_suffix=location_suffix, gl=gl)
            if i < SERPAPI_QUERIES_PER_RUN
            else []
        )
        jobs = (
            serpapi_results
            + search_linkedin_glassdoor(query, location="Dubai, United Arab Emirates", geo_id="106204383")
            + search_indeed(query, email=INDEED_EMAIL, password=INDEED_PASSWORD, location="Dubai")
            + search_gulftalen(query, email=GULFTALEN_EMAIL, password=GULFTALEN_PASSWORD)
            + search_naukrigulf(query, email=NAUKRIGULF_EMAIL, password=NAUKRIGULF_PASSWORD)
        )

        for job in jobs:
            title = job["title"]
            company = job["company"]

            # --- 1. Deduplication ---
            if db.is_duplicate(job["id"]):
                logger.info(f"  [SKIP] duplicate: {title} @ {company}")
                continue

            logger.info(f"  [NEW]  {title} @ {company}")

            # --- 2. Link verification ---
            url = job.get("url", "")
            if url:
                logger.info(f"         Verifying link...")
                v = verify_job_link(url, title)
                job["link_verified"] = v["is_valid"]
                job["link_verify_reason"] = v["reason"]
                status = "✓" if v["is_valid"] else "✗"
                logger.info(f"         {status} {v['reason']}")

                # If primary link fails, try alternative apply options
                if not v["is_valid"]:
                    for alt in job.get("all_apply_options", [])[1:]:
                        alt_url = alt.get("link", "")
                        if alt_url and "google.com" not in alt_url:
                            logger.info(f"         Trying alt link: {alt.get('site', '')}...")
                            v2 = verify_job_link(alt_url, title)
                            if v2["is_valid"]:
                                job["url"] = alt_url
                                job["source"] = alt.get("site", job["source"])
                                job["link_verified"] = True
                                job["link_verify_reason"] = v2["reason"] + " (used alt link)"
                                logger.info(f"         ✓ Alt link works: {alt_url}")
                                break
            else:
                job["link_verified"] = False
                job["link_verify_reason"] = "No URL returned by scraper"

            # --- 3. Pre-match filters (saves API calls) ---
            if link_is_dead(job):
                logger.info(f"         [SKIP] link unavailable — job likely expired")
                db.mark_seen(job["id"], title, company, job.get("url", ""))
                continue

            if requires_arabic(job):
                logger.info(f"         [SKIP] Arabic language required")
                db.mark_seen(job["id"], title, company, job.get("url", ""))
                continue

            # --- 4. Profile matching via Claude ---
            logger.info(f"         Analysing match...")
            analysis = match_job_to_profile(job, PROFILE, claude)
            job.update(analysis)
            logger.info(f"         Match: {analysis.get('match_percentage', 0)}%")

            # --- 5. Generate LaTeX resume + cover letter for high-match jobs ---
            if analysis.get("match_percentage", 0) >= 60:
                resume_path = generate_latex_resume(PROFILE, job, OUTPUT_DIR)
                job["resume_path"] = resume_path
                logger.info(f"         Resume: {resume_path}")
                cover_path = generate_latex_cover_letter(PROFILE, job, analysis, claude, OUTPUT_DIR)
                job["cover_letter_path"] = cover_path
                logger.info(f"         Cover letter: {cover_path}")

            # --- 6. Mark as seen so we don't process it again ---
            db.mark_seen(job["id"], title, company, job.get("url", ""))
            new_jobs.append(job)

            time.sleep(1.5)  # polite rate-limiting

        time.sleep(2)  # pause between queries

    # --- 6. Export + Email ---
    if new_jobs:
        out = export_to_excel(new_jobs, OUTPUT_DIR)
        logger.info(f"\n{'='*60}")
        logger.info(f"  {len(new_jobs)} new jobs written to:")
        logger.info(f"  {out}")
        logger.info(f"{'='*60}\n")
        send_results(out, new_jobs, GMAIL_APP_PASSWORD)
    else:
        logger.info("No new jobs found this scan.")

    logger.info("=== Scan complete ===\n")


def main():
    parser = argparse.ArgumentParser(description="Job scanning agent for Gordon Mc Arthur")
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run on a daily schedule (08:00 Dubai time) instead of once",
    )
    args = parser.parse_args()

    if not SERPAPI_KEY:
        logger.error("SERPAPI_KEY not set. Copy .env.example to .env and add your keys.")
        return
    if not ANTHROPIC_API_KEY:
        logger.error("ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your keys.")
        return

    # Always run once immediately
    run_scan()

    if args.schedule:
        scheduler = BlockingScheduler(timezone="Asia/Dubai")
        scheduler.add_job(run_scan, "cron", hour=8, minute=0)
        logger.info("Scheduler active — next run at 08:00 Dubai time. Press Ctrl+C to stop.")
        try:
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()

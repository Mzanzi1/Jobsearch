"""
Job Agent — Germany region.

Run once:   python run_germany.py
Scheduled:  python run_germany.py --schedule   (runs daily at 08:00 Dubai time)

Uses the same pipeline as main.py (same profile, same Claude matching, same Excel format)
but searches German job boards and writes to a separate output folder and database.
"""

import argparse
import logging
import time
from datetime import datetime

import anthropic
from apscheduler.schedulers.blocking import BlockingScheduler

from config import (
    ANTHROPIC_API_KEY,
    GMAIL_APP_PASSWORD,
    PROFILE,
    SERPAPI_KEY,
)
from config_germany import (
    DB_PATH,
    LINKEDIN_GEO_ID,
    LINKEDIN_LOCATION,
    LOCATION_NAME,
    OUTPUT_DIR,
    SERPAPI_GL,
    SERPAPI_LOCATION_SUFFIX,
    SERPAPI_QUERIES_PER_RUN,
)
from database import JobDatabase
from emailer import send_results
from exporter import export_to_excel
from filters import link_is_dead, requires_arabic
from linkedin_glassdoor_scraper import search_linkedin_glassdoor
from matcher import match_job_to_profile
from query_generator import generate_queries
from resume import generate_latex_cover_letter, generate_latex_resume
from scraper import search_jobs
from verifier import verify_job_link

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.FileHandler("job_agent_germany.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

db = JobDatabase(DB_PATH)
claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def run_scan():
    logger.info(f"=== Germany scan started {datetime.now().strftime('%Y-%m-%d %H:%M')} ===")
    logger.info(f"Jobs already seen in database: {db.count()}")

    new_jobs: list[dict] = []

    queries = generate_queries(claude, location=LOCATION_NAME)
    for i, query in enumerate(queries):
        logger.info(f"Searching: '{query}'")
        serpapi_results = (
            search_jobs(query, SERPAPI_KEY, location_suffix=SERPAPI_LOCATION_SUFFIX, gl=SERPAPI_GL)
            if i < SERPAPI_QUERIES_PER_RUN
            else []
        )
        jobs = serpapi_results + search_linkedin_glassdoor(
            query, location=LINKEDIN_LOCATION, geo_id=LINKEDIN_GEO_ID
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

                if not v["is_valid"]:
                    for alt in job.get("all_apply_options", [])[1:]:
                        alt_url = alt.get("link", "")
                        if alt_url and "google.com" not in alt_url:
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

            # --- 5. LaTeX resume + cover letter for high-match jobs ---
            if analysis.get("match_percentage", 0) >= 60:
                resume_path = generate_latex_resume(PROFILE, job, OUTPUT_DIR)
                job["resume_path"] = resume_path
                logger.info(f"         Resume: {resume_path}")
                cover_path = generate_latex_cover_letter(PROFILE, job, analysis, claude, OUTPUT_DIR)
                job["cover_letter_path"] = cover_path
                logger.info(f"         Cover letter: {cover_path}")

            # --- 6. Mark as seen ---
            db.mark_seen(job["id"], title, company, job.get("url", ""))
            new_jobs.append(job)

            time.sleep(1.5)

        time.sleep(2)

    # --- 6. Export + Email ---
    if new_jobs:
        out = export_to_excel(new_jobs, OUTPUT_DIR)
        logger.info(f"\n{'='*60}")
        logger.info(f"  {len(new_jobs)} new Germany jobs written to:")
        logger.info(f"  {out}")
        logger.info(f"{'='*60}\n")
        send_results(out, new_jobs, GMAIL_APP_PASSWORD)
    else:
        logger.info("No new Germany jobs found this scan.")

    logger.info("=== Germany scan complete ===\n")


def main():
    parser = argparse.ArgumentParser(description="Job Agent — Germany region")
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run on a daily schedule (09:00 Dubai time) instead of once",
    )
    args = parser.parse_args()

    if not SERPAPI_KEY:
        logger.error("SERPAPI_KEY not set in .env")
        return
    if not ANTHROPIC_API_KEY:
        logger.error("ANTHROPIC_API_KEY not set in .env")
        return

    run_scan()

    if args.schedule:
        scheduler = BlockingScheduler(timezone="Asia/Dubai")
        # Run Germany scan an hour after UAE (08:00) to avoid concurrent API load
        scheduler.add_job(run_scan, "cron", hour=9, minute=0)
        logger.info("Scheduler active — next Germany run at 09:00 Dubai time. Ctrl+C to stop.")
        try:
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()

"""
Sends the job scan results email via Gmail SMTP.

Setup (one-time):
  1. Go to myaccount.google.com/security
  2. Enable 2-Step Verification if not already on
  3. Search "App passwords" → create one named "Job Agent"
  4. Add to .env:  GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
     (the 16-char password Gmail gives you — spaces are fine)
"""

import logging
import os
import smtplib
from datetime import datetime
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)

_GMAIL_USER = "mad.gordon@gmail.com"
_TO = "mad.gordon@gmail.com"


def send_results(excel_path: str, jobs: list[dict], app_password: str) -> bool:
    """
    Email the Excel file to Gordon with a plain-text summary in the body.
    Returns True on success, False on failure.
    """
    if not app_password:
        logger.error("GMAIL_APP_PASSWORD not set — skipping email")
        return False

    new_count = len(jobs)
    top_jobs = sorted(jobs, key=lambda j: j.get("match_percentage", 0), reverse=True)[:5]
    date_str = datetime.now().strftime("%d %b %Y")

    # ── Email body ───────────────────────────────────────────────────────────
    body_lines = [
        f"Hi Gordon,",
        f"",
        f"Your job agent completed a scan on {date_str} and found {new_count} new matching role(s).",
        f"The full results are attached as an Excel file.",
        f"",
        f"── Top {min(5, new_count)} matches ──────────────────────────────",
    ]

    for i, job in enumerate(top_jobs, 1):
        pct = job.get("match_percentage", 0)
        verified = "✓" if job.get("link_verified") else "✗"
        body_lines += [
            f"",
            f"{i}. {job['title']} — {job['company']} ({job['location']})",
            f"   Match: {pct}%   |   Salary: {job.get('salary', 'Not specified')}",
            f"   Source: {job.get('source', '')}   |   Link verified: {verified}",
            f"   Apply: {job.get('url', 'N/A')}",
            f"   {job.get('match_summary', '')}",
        ]

    body_lines += [
        f"",
        f"────────────────────────────────────────────────────",
        f"Open the attached Excel to see all matches, full job descriptions,",
        f"interview questions, and tailored application tips.",
        f"",
        f"Good luck!",
        f"— Your Job Agent",
    ]

    body = "\n".join(body_lines)

    # ── Build message ────────────────────────────────────────────────────────
    msg = MIMEMultipart()
    msg["From"] = _GMAIL_USER
    msg["To"] = _TO
    msg["Subject"] = f"Job Agent — {new_count} new match(es) found [{date_str}]"
    msg.attach(MIMEText(body, "plain"))

    # ── Attach Excel ─────────────────────────────────────────────────────────
    if excel_path and os.path.exists(excel_path):
        with open(excel_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={os.path.basename(excel_path)}",
        )
        msg.attach(part)
    else:
        logger.warning("Excel file not found — sending email without attachment")

    # ── Send ─────────────────────────────────────────────────────────────────
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(_GMAIL_USER, app_password.replace(" ", ""))
            server.sendmail(_GMAIL_USER, _TO, msg.as_string())
        logger.info(f"Email sent to {_TO}")
        return True
    except smtplib.SMTPAuthenticationError:
        logger.error(
            "Gmail authentication failed. Check your App Password in .env "
            "(GMAIL_APP_PASSWORD). It must be a 16-character App Password, "
            "not your regular Gmail password."
        )
        return False
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False

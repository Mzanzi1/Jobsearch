"""
Profile-to-job matcher using Claude.

Sends the full candidate profile + job description to Claude and gets back:
  - match_percentage (0–100)
  - match_summary
  - strengths  (bullet list)
  - gaps       (bullet list)
  - interview_questions (5 questions tailored to this specific role)
  - application_tips
"""

import json
import logging

import anthropic

logger = logging.getLogger(__name__)


def match_job_to_profile(job: dict, profile: dict, client: anthropic.Anthropic) -> dict:
    achievements = profile.get("achievements", [])
    languages = profile.get("languages", [])
    profile_block = f"""
CANDIDATE: {profile['name']}
Location: {profile['location']}
Headline: {profile['headline']}
Availability: {profile.get('availability', '')}
Languages: {', '.join(languages)}

SUMMARY:
{profile['summary']}

EXPERIENCE:
{chr(10).join(f"  • {e['role']} @ {e['company']} | {e['period']} | {e['location']}" for e in profile['experience'])}

EDUCATION:
{chr(10).join(f"  • {e['degree']} – {e['field']} | {e['institution']} | {e['period']}" for e in profile['education'])}

KEY ACHIEVEMENTS:
{chr(10).join(f"  • {a}" for a in achievements)}

SKILLS: {', '.join(profile['skills'])}
""".strip()

    job_block = f"""
TITLE: {job['title']}
COMPANY: {job['company']}
LOCATION: {job['location']}
SALARY: {job.get('salary', 'Not specified')}

DESCRIPTION:
{job.get('description', '')[:3500]}
""".strip()

    prompt = f"""You are a senior recruiter and career coach with deep knowledge of the UAE/MENA job market.

Analyse the fit between this candidate and job posting, then respond with ONLY a valid JSON object — no prose, no markdown fences.

{profile_block}

---

{job_block}

---

Return exactly this JSON structure:
{{
  "match_percentage": <integer 0-100>,
  "match_summary": "<2-3 sentences explaining the overall fit>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "gaps": ["<gap 1>", "<gap 2>"],
  "interview_questions": [
    "<behavioural/technical question 1 specific to this role>",
    "<question 2>",
    "<question 3>",
    "<question 4>",
    "<question 5>"
  ],
  "application_tips": "<1-2 sentences of specific advice for this application>"
}}

Rules:
- match_percentage must reflect genuine alignment — do not inflate it
- interview_questions must be tailored to the specific job, not generic
- strengths and gaps must be concrete, not vague
"""

    try:
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1200,
            messages=[{"role": "user", "content": prompt}],
        )
        text = msg.content[0].text.strip()
        # Strip accidental markdown fences
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        logger.error(f"Match analysis failed for '{job['title']}': {e}")
        return {
            "match_percentage": 0,
            "match_summary": f"Analysis error: {e}",
            "strengths": [],
            "gaps": [],
            "interview_questions": [],
            "application_tips": "",
        }

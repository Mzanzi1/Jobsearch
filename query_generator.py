"""
Generates job search queries dynamically from the candidate's profile using Claude.

Called once at the start of each scan so queries stay aligned with the profile
as it evolves (e.g. MBA graduation, new certifications, changing target seniority).
Falls back to the hardcoded SEARCH_QUERIES in config.py if generation fails.
"""

import json
import logging

import anthropic

from config import PROFILE, SEARCH_QUERIES

logger = logging.getLogger(__name__)


def generate_queries(
    client: anthropic.Anthropic,
    location: str = "UAE, Saudi Arabia, and Qatar",
    count: int = 10,
) -> list[str]:
    """
    Ask Claude to produce `count` Google Jobs search strings tuned to the profile
    and the target *location*. Returns the hardcoded fallback list if the call fails.
    """
    profile_block = f"""
Name: {PROFILE['name']}
Headline: {PROFILE['headline']}
Summary: {PROFILE['summary']}
Current role: {PROFILE['experience'][0]['role']} at {PROFILE['experience'][0]['company']}
Career span: {PROFILE['experience'][-1]['company']} → ... → {PROFILE['experience'][0]['company']}
Education: {', '.join(e['degree'] + ' (' + e['period'] + ')' for e in PROFILE['education'])}
Skills: {', '.join(PROFILE['skills'])}
""".strip()

    prompt = f"""You are a job market specialist helping a senior professional find roles in {location}.

CANDIDATE PROFILE:
{profile_block}

TARGET LOCATION: {location}

Generate exactly {count} Google Jobs search query strings that will surface relevant open roles for this candidate in {location}.

Rules:
- Each query must be something you'd type directly into Google Jobs or LinkedIn Jobs
- Distribute queries across these target role categories — cover at least 4-5 different categories per run:
  1. Regional & Executive Leadership (Regional Business Transformation Executive/Director, VP Regional Operations, Regional Director)
  2. Technical Operations (Head of Technical Operations, Director of Operations, VP Operations)
  3. Product Management (Head of Product, Senior PM, Portfolio Manager — mobile/telecom/IoT/devices)
  4. Account Management (Senior Account Manager, Key Account Manager, Strategic Account Manager, National Account Manager)
  5. Partnerships & Alliances (Partner Manager, Alliance Manager, Channel Manager, Channel Development Manager, Strategic Partnerships Director)
  6. Digital Transformation (Digital Transformation Manager, Head of Digital, Digital Operations Manager)
  7. Technology Management (Head of Technology, Technology Manager, Technical Director)
  8. Project & Programme Delivery (Programme Manager, Delivery Manager, Technical Programme Manager, PMO Director)
  9. General & Regional Management (General Manager, Country Manager, Regional Manager, Regional Director)
  10. Data, Analytics & Consulting (Head of Analytics, Business Intelligence Manager, Technology Consultant, Management Consultant, Solutions Sales Manager)
- Do NOT put all queries into just one or two categories — spread across at least 4-5 categories per run
- Cover a range of seniority levels (Head, Director, Senior Manager, VP) within each query
- Tailor queries to the job market context of {location} — relevant industries, major employers, typical role titles; spread queries across the different markets in {location} rather than concentrating on just one
- Vary the role titles — do NOT repeat the same role with just a different location keyword
- Return ONLY a JSON array of strings — no explanation, no markdown

Example format:
["query one", "query two", ...]
"""

    try:
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = msg.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        queries = json.loads(text)
        if isinstance(queries, list) and len(queries) > 0:
            logger.info(f"Generated {len(queries)} dynamic search queries for {location}")
            for i, q in enumerate(queries, 1):
                logger.info(f"  {i:>2}. {q}")
            return queries
    except Exception as e:
        logger.warning(f"Dynamic query generation failed, using hardcoded fallback: {e}")

    return SEARCH_QUERIES

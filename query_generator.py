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
    location: str = "Dubai, UAE",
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
- IMPORTANT: Distribute queries EQUALLY across these three disciplines — roughly {count // 3} queries each:
  1. Technical Operations (Head of Technical Operations, Director of Operations, Regional Operations Manager, VP Operations)
  2. Product Management (Head of Product Management, Senior Product Manager, Director of Product, Portfolio Manager — mobile/telecom/IoT/consumer electronics)
  3. OEM Account & Partner Management (OEM Account Manager, Partner Manager, Channel Director, BD Director — telecom/mobile/tech)
- Cover a range of seniority levels (Head, Director, Senior Manager, VP) within each discipline
- Tailor queries to the job market context of {location} — relevant industries, major employers, typical role titles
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

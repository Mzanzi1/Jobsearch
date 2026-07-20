import re

_ARABIC_RE = re.compile(
    r"arabic\s+speaker"
    r"|arabic[\s-]+speaking"
    r"|speak\s+arabic"
    r"|fluent\s+in\s+arabic"
    r"|arabic\s+fluency"
    r"|arabic\s+proficiency"
    r"|arabic\s+language\s+(?:is\s+)?(?:required|mandatory|essential|preferred)"
    r"|arabic\s+(?:is\s+)?(?:required|mandatory|essential)"
    r"|must\s+(?:speak|know)\s+arabic"
    r"|native\s+arabic"
    r"|arabic\s+native"
    r"|bilingual.*arabic"
    r"|\(arabic\)"
    r"|arabic\s+[&+]\s+english\s+(?:is\s+)?(?:required|mandatory|essential)"
    r"|arabic\s+is\s+a\s+must",
    re.IGNORECASE,
)


def requires_arabic(job: dict) -> bool:
    text = f"{job.get('title', '')} {job.get('description', '')}"
    return bool(_ARABIC_RE.search(text))


def link_is_dead(job: dict) -> bool:
    return not job.get("link_verified", True)

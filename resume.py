"""
LaTeX resume + cover letter generator for roles with >= 60% match.

Compile with:  pdflatex <filename>.tex
Requires: texlive-full  (macOS: brew install --cask mactex)
"""

import logging
import os
import re
import subprocess
from datetime import date, datetime

logger = logging.getLogger(__name__)

_PDFLATEX = "/usr/local/texlive/2026/bin/universal-darwin/pdflatex"

_DIR = os.path.dirname(os.path.abspath(__file__))
_CV_OPS = os.path.join(_DIR, "cv_ops.tex")
_CV_PARTNERSHIPS = os.path.join(_DIR, "cv_partnerships.tex")
_CV_TRANSFORMATION = os.path.join(_DIR, "cv_transformation.tex")

# Keyword sets for CV routing — scored against job title + first 600 chars of description
_PARTNERSHIPS_KW = {
    "account manager", "account management", "key account", "strategic account",
    "national account", "partner manager", "alliance manager", "channel manager",
    "channel director", "channel development", "customer success", "solutions sales",
    "business development", "sales director", "commercial director", "general manager",
    "country manager", "regional manager",
}
_TRANSFORMATION_KW = {
    "transformation", "programme manager", "program manager", "project manager",
    "pmo", "delivery manager", "technical programme", "consultant", "consulting",
    "analytics manager", "business intelligence", "head of analytics", "data manager",
    "process improvement", "digital operations", "digital transformation", "head of digital",
}


def _select_cv_template(job: dict) -> str:
    text = (job.get("title", "") + " " + job.get("description", "")[:600]).lower()
    p = sum(1 for kw in _PARTNERSHIPS_KW if kw in text)
    t = sum(1 for kw in _TRANSFORMATION_KW if kw in text)
    if p > t:
        tmpl = _CV_PARTNERSHIPS
    elif t > 0:
        tmpl = _CV_TRANSFORMATION
    else:
        tmpl = _CV_OPS
    logger.info(f"         CV variant: {os.path.basename(tmpl)} (p={p}, t={t})")
    return tmpl


def _compile_pdf(tex_path: str, output_dir: str):
    """Compile a .tex file to PDF. Returns the PDF path on success, None on failure."""
    try:
        result = subprocess.run(
            [_PDFLATEX, "-interaction=nonstopmode", "-output-directory", output_dir, tex_path],
            capture_output=True,
            timeout=30,
        )
        # Run twice so references/headers render correctly
        if result.returncode == 0:
            subprocess.run(
                [_PDFLATEX, "-interaction=nonstopmode", "-output-directory", output_dir, tex_path],
                capture_output=True,
                timeout=30,
            )
        # Clean up pdflatex auxiliary files
        base = os.path.splitext(tex_path)[0]
        for ext in (".aux", ".log", ".out"):
            try:
                os.remove(base + ext)
            except FileNotFoundError:
                pass
        pdf_path = base + ".pdf"
        if os.path.exists(pdf_path):
            return pdf_path
    except Exception as e:
        logger.warning(f"PDF compilation failed: {e}")
    return None


def _tex_escape(text: str) -> str:
    """Escape special LaTeX characters."""
    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for char, escaped in replacements:
        text = text.replace(char, escaped)
    return text


def _safe_filename(company: str) -> str:
    return re.sub(r"[^\w\-]", "_", company)[:40]


def generate_latex_resume(profile: dict, job: dict, output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)

    template = _select_cv_template(job)
    fname = f"resume_{_safe_filename(job['company'])}_{datetime.now().strftime('%Y%m%d')}.tex"
    fpath = os.path.join(output_dir, fname)

    try:
        with open(template, "r") as f:
            tex_content = f.read()
    except FileNotFoundError:
        logger.error(f"CV template not found: {template}")
        return fpath

    with open(fpath, "w") as f:
        f.write(tex_content)

    pdf = _compile_pdf(fpath, output_dir)
    if pdf:
        logger.info(f"         PDF compiled: {pdf}")

    return pdf or fpath


def generate_latex_cover_letter(
    profile: dict,
    job: dict,
    analysis: dict,
    client,
    output_dir: str,
) -> str:
    """Generate a tailored LaTeX cover letter for a high-match job."""
    os.makedirs(output_dir, exist_ok=True)

    fname = f"cover_{_safe_filename(job['company'])}_{datetime.now().strftime('%Y%m%d')}.tex"
    fpath = os.path.join(output_dir, fname)

    strengths_block = "\n".join(f"- {s}" for s in analysis.get("strengths", []))
    prompt = f"""Write a professional cover letter body (3 paragraphs, ~200 words) for this job application.

CANDIDATE: {profile['name']}
CURRENT ROLE: {profile['experience'][0]['role']} at {profile['experience'][0]['company']}
APPLYING FOR: {job['title']} at {job['company']} ({job['location']})

KEY STRENGTHS FOR THIS ROLE:
{strengths_block}

APPLICATION TIP: {analysis.get('application_tips', '')}

JOB CONTEXT: {job.get('description', '')[:800]}

Write ONLY the 3-paragraph body — no salutation, no sign-off, no explanation.
- Para 1: Express genuine interest in this specific role and company; lead with the strongest matching credential.
- Para 2: 2-3 concrete achievements that directly address the role requirements.
- Para 3: Brief closing — enthusiasm, clear value proposition, call to action.
Be specific and direct. No generic filler."""

    try:
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        letter_body = msg.content[0].text.strip()
    except Exception as e:
        logger.error(f"Cover letter generation failed for '{job['title']}': {e}")
        letter_body = f"[Cover letter generation failed: {e}]"

    paragraphs = [_tex_escape(p.strip()) for p in letter_body.split("\n\n") if p.strip()]
    body_latex = "\n\n".join(paragraphs)
    today = date.today().strftime("%B %d, %Y")

    latex = rf"""\documentclass[11pt,a4paper]{{article}}

\usepackage{{geometry}}
\geometry{{top=2.5cm, bottom=2.5cm, left=2.5cm, right=2.5cm}}
\usepackage[hidelinks]{{hyperref}}
\usepackage{{parskip}}
\usepackage{{microtype}}

\pagestyle{{empty}}
\setlength{{\parindent}}{{0pt}}

\begin{{document}}

% --- Header ---
{{\large \textbf{{{_tex_escape(profile['name'])}}}}} \\[2pt]
{_tex_escape(profile['location'])} \quad $\cdot$ \quad
\href{{mailto:{profile['email']}}}{{{profile['email']}}} \quad $\cdot$ \quad
{_tex_escape(profile['phone'])} \\
\href{{{profile['linkedin']}}}{{{profile['linkedin']}}}

\vspace{{0.6cm}}
{today}

\vspace{{0.6cm}}
\textbf{{Re: {_tex_escape(job['title'])}}} \\
{_tex_escape(job['company'])}

\vspace{{0.5cm}}
Dear Hiring Manager,

\vspace{{0.3cm}}
{body_latex}

\vspace{{0.6cm}}
Yours sincerely,

\vspace{{1.2cm}}
\textbf{{{_tex_escape(profile['name'])}}}

\end{{document}}
"""

    with open(fpath, "w") as f:
        f.write(latex)

    pdf = _compile_pdf(fpath, output_dir)
    if pdf:
        logger.info(f"         PDF compiled: {pdf}")

    return pdf or fpath

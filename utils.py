"""
utils.py — Core helper functions for the AI Resume Analyzer
Handles PDF extraction, keyword analysis, ATS scoring, and AI feedback.
"""

import re
import io
from collections import Counter

import fitz  # PyMuPDF
import google.generativeai as genai
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch


# ─────────────────────────────────────────────
# 1. PDF TEXT EXTRACTION
# ─────────────────────────────────────────────

def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract plain text from an uploaded PDF using PyMuPDF (fitz).
    Returns cleaned, normalized text.
    """
    pdf_bytes = uploaded_file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

    full_text = []
    for page in doc:
        full_text.append(page.get_text("text"))

    doc.close()
    raw = "\n".join(full_text)

    # Normalize whitespace
    clean = re.sub(r'\n{3,}', '\n\n', raw)
    clean = re.sub(r'[ \t]+', ' ', clean)
    return clean.strip()


# ─────────────────────────────────────────────
# 2. KEYWORD EXTRACTION
# ─────────────────────────────────────────────

# Common English stop words to filter out
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "dare",
    "ought", "used", "i", "you", "he", "she", "it", "we", "they", "me",
    "him", "her", "us", "them", "my", "your", "his", "its", "our", "their",
    "this", "that", "these", "those", "what", "which", "who", "whom",
    "as", "if", "then", "than", "so", "not", "no", "nor", "yet", "both",
    "either", "neither", "each", "every", "all", "any", "few", "more",
    "most", "other", "such", "into", "through", "during", "including",
    "also", "just", "very", "about", "above", "after", "before", "between",
    "using", "based", "within", "across", "along", "among", "per",
}

def extract_keywords(text: str, top_n: int = 60) -> list[str]:
    """
    Extract meaningful keywords from text.
    Returns a list of lowercase keyword strings.
    """
    # Lowercase and pull out word-like tokens (letters, digits, hyphens, dots)
    tokens = re.findall(r'\b[a-zA-Z][a-zA-Z0-9+#.\-]{1,}\b', text.lower())

    # Filter stop words and very short tokens
    filtered = [t for t in tokens if t not in STOP_WORDS and len(t) > 2]

    # Count frequencies and return most common
    freq = Counter(filtered)
    return [word for word, _ in freq.most_common(top_n)]


# ─────────────────────────────────────────────
# 3. ATS SCORE CALCULATION
# ─────────────────────────────────────────────

def calculate_ats_score(resume_text: str, jd_text: str) -> dict:
    """
    Compare resume keywords against job description keywords.
    Returns a dict with score, matched skills, and missing skills.
    """
    resume_kws = set(extract_keywords(resume_text, top_n=80))
    jd_kws     = set(extract_keywords(jd_text,     top_n=80))

    if not jd_kws:
        return {"score": 0, "matched": [], "missing": [], "total_jd": 0}

    matched = sorted(resume_kws & jd_kws)
    missing = sorted(jd_kws  - resume_kws)

    # Base score = overlap ratio
    raw_score = len(matched) / len(jd_kws) * 100

    # Bonus: length check (penalise extremely short resumes)
    word_count = len(resume_text.split())
    if word_count < 150:
        raw_score *= 0.75
    elif word_count < 300:
        raw_score *= 0.90

    score = min(round(raw_score, 1), 100.0)

    return {
        "score":    score,
        "matched":  matched,
        "missing":  missing,
        "total_jd": len(jd_kws),
        "total_resume": len(resume_kws),
    }


# ─────────────────────────────────────────────
# 4. AI FEEDBACK VIA GEMINI
# ─────────────────────────────────────────────

def generate_ai_feedback(
    resume_text: str,
    jd_text: str,
    ats_result: dict,
    api_key: str,
) -> dict:
    """
    Call Google Gemini to generate structured resume improvement feedback.
    Returns a dict with keys: summary, strengths, improvements, keywords_to_add, tailored_summary.
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    missing_preview = ", ".join(ats_result["missing"][:20])
    matched_preview = ", ".join(ats_result["matched"][:20])

    prompt = f"""
You are an expert ATS resume consultant and career coach.

### Resume Text:
{resume_text[:3000]}

### Job Description:
{jd_text[:2000]}

### ATS Analysis:
- ATS Score: {ats_result['score']}%
- Matched Keywords: {matched_preview}
- Missing Keywords: {missing_preview}

Provide a structured analysis with EXACTLY these sections (use these headings verbatim):

**EXECUTIVE SUMMARY**
2–3 sentences on how well this resume matches the role.

**STRENGTHS**
- List 4–5 specific strengths from the resume relevant to this JD.

**AREAS FOR IMPROVEMENT**
- List 5–7 concrete, actionable improvements.

**KEYWORDS TO ADD**
- List the top 8–10 missing keywords/phrases the candidate should weave into their resume.

**TAILORED PROFESSIONAL SUMMARY**
Write a 3–4 sentence professional summary the candidate can paste directly into their resume, optimised for this specific role and ATS.

Be specific, concise, and professional. Avoid generic advice.
"""

    response = model.generate_content(prompt)
    raw = response.text

    # Parse sections
    def extract_section(heading: str, next_heading: str | None) -> str:
        pattern = (
            rf"\*\*{re.escape(heading)}\*\*(.*?)"
            + (rf"\*\*{re.escape(next_heading)}\*\*" if next_heading else r"$")
        )
        m = re.search(pattern, raw, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    sections = [
        "EXECUTIVE SUMMARY",
        "STRENGTHS",
        "AREAS FOR IMPROVEMENT",
        "KEYWORDS TO ADD",
        "TAILORED PROFESSIONAL SUMMARY",
    ]

    parsed = {}
    for i, sec in enumerate(sections):
        next_sec = sections[i + 1] if i + 1 < len(sections) else None
        parsed[sec] = extract_section(sec, next_sec)

    return {
        "summary":          parsed.get("EXECUTIVE SUMMARY", ""),
        "strengths":        parsed.get("STRENGTHS", ""),
        "improvements":     parsed.get("AREAS FOR IMPROVEMENT", ""),
        "keywords_to_add":  parsed.get("KEYWORDS TO ADD", ""),
        "tailored_summary": parsed.get("TAILORED PROFESSIONAL SUMMARY", ""),
        "raw":              raw,
    }


# ─────────────────────────────────────────────
# 5. DOWNLOADABLE PDF REPORT
# ─────────────────────────────────────────────

def generate_pdf_report(
    ats_result: dict,
    ai_feedback: dict,
    candidate_name: str = "Candidate",
) -> bytes:
    """
    Build a professional PDF report using ReportLab.
    Returns raw bytes ready for st.download_button.
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#6C63FF"),
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "SectionHead",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#6C63FF"),
        spaceBefore=14,
        spaceAfter=4,
        borderPad=2,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#E0E0E0"),
    )
    sub_style = ParagraphStyle(
        "Sub",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#AAAAAA"),
    )

    story = []

    # ── Header ──────────────────────────────────
    story.append(Paragraph("AI Resume Analyzer Report", title_style))
    story.append(Paragraph(f"Prepared for: {candidate_name}", sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#6C63FF")))
    story.append(Spacer(1, 10))

    # ── ATS Score Card ───────────────────────────
    score = ats_result["score"]
    score_color = (
        "#4CAF50" if score >= 70 else
        "#FF9800" if score >= 45 else
        "#F44336"
    )
    table_data = [[
        Paragraph(f"<font size='28' color='{score_color}'><b>{score}%</b></font>", styles["Normal"]),
        Paragraph(
            f"<b>ATS Compatibility Score</b><br/>"
            f"Matched Keywords: {len(ats_result['matched'])}<br/>"
            f"Missing Keywords: {len(ats_result['missing'])}<br/>"
            f"JD Keywords Analysed: {ats_result['total_jd']}",
            body_style,
        ),
    ]]
    score_table = Table(table_data, colWidths=[1.5 * inch, 5 * inch])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1E1E2E")),
        ("ROUNDEDCORNERS", [8]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 12))

    # ── Matched / Missing Keywords ───────────────
    story.append(Paragraph("Keyword Analysis", heading_style))

    def kw_table(label, kws, bg):
        if not kws:
            return
        text = "  •  ".join(kws[:30])
        t_data = [[Paragraph(f"<b>{label}</b>", body_style),
                   Paragraph(text, body_style)]]
        t = Table(t_data, colWidths=[1.3 * inch, 5.2 * inch])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(t)
        story.append(Spacer(1, 6))

    kw_table("✅ Matched", ats_result["matched"], "#1B2A1B")
    kw_table("❌ Missing", ats_result["missing"], "#2A1B1B")

    # ── AI Feedback Sections ─────────────────────
    sections = [
        ("Executive Summary",          ai_feedback.get("summary", "")),
        ("Strengths",                   ai_feedback.get("strengths", "")),
        ("Areas for Improvement",       ai_feedback.get("improvements", "")),
        ("Keywords to Add",             ai_feedback.get("keywords_to_add", "")),
        ("Tailored Professional Summary", ai_feedback.get("tailored_summary", "")),
    ]

    for title, content in sections:
        if not content:
            continue
        story.append(Paragraph(title, heading_style))
        # Clean markdown bold markers for PDF
        clean = re.sub(r'\*\*(.*?)\*\*', r'\1', content)
        for line in clean.split("\n"):
            line = line.strip()
            if line:
                story.append(Paragraph(line, body_style))
        story.append(Spacer(1, 6))

    # ── Footer ───────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#444")))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Generated by AI Resume Analyzer  •  Powered by Google Gemini  •  PyMuPDF",
        sub_style,
    ))

    doc.build(story)
    return buf.getvalue()

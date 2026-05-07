"""
app.py — AI Resume Analyzer
Main Streamlit application entry point.
"""

import streamlit as st

# ── Page config (MUST be first Streamlit call) ──────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Imports ─────────────────────────────────────────────────────────────────
from utils import (
    extract_text_from_pdf,
    calculate_ats_score,
    generate_ai_feedback,
    generate_pdf_report,
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global & background ── */
html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
    color: #E0E0E0;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #12122a 0%, #1a1a3e 100%) !important;
    border-right: 1px solid #2a2a5a;
}
[data-testid="stSidebar"] .css-1d391kg { padding-top: 2rem; }

/* ── Cards ── */
.card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(108,99,255,0.3);
    border-radius: 16px;
    padding: 1.5rem;
    margin: 0.5rem 0;
    backdrop-filter: blur(10px);
    transition: border-color 0.2s;
}
.card:hover { border-color: rgba(108,99,255,0.7); }

/* ── Score badge ── */
.score-badge {
    font-size: 3.5rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -2px;
}
.score-excellent { color: #4CAF50; }
.score-good      { color: #8BC34A; }
.score-average   { color: #FF9800; }
.score-poor      { color: #F44336; }

/* ── Skill chips ── */
.chip {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 3px 3px;
    letter-spacing: 0.3px;
}
.chip-green { background: #1b3a1b; color: #81C784; border: 1px solid #388E3C; }
.chip-red   { background: #3a1b1b; color: #EF9A9A; border: 1px solid #C62828; }

/* ── Section headers ── */
.section-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #9C8FFF;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ── AI feedback text ── */
.ai-text {
    background: rgba(255,255,255,0.03);
    border-left: 3px solid #6C63FF;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
    font-size: 0.93rem;
    line-height: 1.75;
    color: #D0D0E8;
    white-space: pre-wrap;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #6C63FF, #a78bfa);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.6rem 1.5rem;
    font-weight: 700;
    font-size: 0.95rem;
    transition: opacity 0.2s, transform 0.1s;
    width: 100%;
}
.stButton > button:hover { opacity: 0.88; transform: translateY(-1px); }

/* ── Progress bar ── */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #6C63FF, #a78bfa);
    border-radius: 8px;
}

/* ── Inputs ── */
.stTextArea textarea, .stFileUploader {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(108,99,255,0.3) !important;
    border-radius: 10px !important;
    color: #E0E0E0 !important;
}

/* ── Dividers ── */
hr { border-color: rgba(108,99,255,0.2); }

/* ── Metric boxes ── */
[data-testid="metric-container"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(108,99,255,0.25);
    border-radius: 12px;
    padding: 0.8rem !important;
}
</style>
""", unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ────────────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 0.5rem;'>
        <div style='font-size:2.5rem;'>🎯</div>
        <div style='font-size:1.3rem; font-weight:800; color:#9C8FFF; margin-top:4px;'>
            Resume Analyzer
        </div>
        <div style='font-size:0.75rem; color:#666; margin-top:2px;'>
            AI-Powered ATS Optimizer
        </div>
    </div>
    <hr>
    """, unsafe_allow_html=True)

    # API Key input
    st.markdown("#### 🔑 Gemini API Key")
    api_key = st.text_input(
        "Enter your key",
        type="password",
        placeholder="AIza...",
        help="Get a free key at https://aistudio.google.com/app/apikey",
        label_visibility="collapsed",
    )
    if api_key:
        st.success("API key saved ✓", icon="🔒")
    else:
        st.warning("Required for AI feedback", icon="⚠️")

    st.markdown("<hr>", unsafe_allow_html=True)

    # Navigation info
    st.markdown("#### 📋 How to Use")
    for step, txt in [
        ("1️⃣", "Upload your PDF resume"),
        ("2️⃣", "Paste the job description"),
        ("3️⃣", "Enter your Gemini API key"),
        ("4️⃣", "Click **Analyze Resume**"),
        ("5️⃣", "Download the PDF report"),
    ]:
        st.markdown(f"{step} {txt}")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:0.75rem; color:#555; text-align:center;'>
        Built with Streamlit · PyMuPDF · Gemini
    </div>
    """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# HEADER
# ────────────────────────────────────────────────────────────────────────────

st.markdown("""
<div style='text-align:center; padding: 1.5rem 0 1rem;'>
    <h1 style='font-size:2.4rem; font-weight:900;
               background: linear-gradient(90deg,#6C63FF,#a78bfa,#c4b5fd);
               -webkit-background-clip:text; -webkit-text-fill-color:transparent;
               margin:0;'>
        🎯 AI Resume Analyzer
    </h1>
    <p style='color:#888; font-size:1rem; margin-top:6px;'>
        Upload your resume · Match against a job description · Get AI-powered feedback
    </p>
</div>
""", unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# INPUT SECTION
# ────────────────────────────────────────────────────────────────────────────

col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="section-title">📄 Resume Upload</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your PDF resume here",
        type=["pdf"],
        help="Only PDF files are supported",
        label_visibility="collapsed",
    )
    if uploaded_file:
        st.success(f"✅  **{uploaded_file.name}**  ({uploaded_file.size / 1024:.1f} KB)")

with col_right:
    st.markdown('<div class="section-title">💼 Job Description</div>', unsafe_allow_html=True)
    jd_text = st.text_area(
        "Paste job description",
        height=180,
        placeholder="Paste the full job description here — including required skills, responsibilities, and qualifications…",
        label_visibility="collapsed",
    )
    if jd_text:
        word_count = len(jd_text.split())
        st.caption(f"📝 {word_count} words entered")

st.markdown("<br>", unsafe_allow_html=True)

# ── Analyze Button ───────────────────────────────────────────────────────────
_, btn_col, _ = st.columns([2, 1, 2])
with btn_col:
    analyze_clicked = st.button("🚀  Analyze Resume", use_container_width=True)


# ────────────────────────────────────────────────────────────────────────────
# ANALYSIS LOGIC
# ────────────────────────────────────────────────────────────────────────────

if analyze_clicked:
    # Validation
    if not uploaded_file:
        st.error("Please upload a PDF resume first.")
        st.stop()
    if not jd_text.strip():
        st.error("Please paste a job description.")
        st.stop()
    if not api_key:
        st.error("Please enter your Gemini API key in the sidebar.")
        st.stop()

    st.markdown("---")

    # ── Step progress ────────────────────────────────────────────────────────
    progress_bar = st.progress(0)
    status_text  = st.empty()

    def update_progress(pct: int, msg: str):
        progress_bar.progress(pct)
        status_text.markdown(
            f"<div style='text-align:center; color:#9C8FFF; font-size:0.9rem;'>{msg}</div>",
            unsafe_allow_html=True,
        )

    # ── Step 1: Extract PDF text ─────────────────────────────────────────────
    update_progress(10, "📄  Extracting text from PDF…")
    try:
        resume_text = extract_text_from_pdf(uploaded_file)
    except Exception as e:
        st.error(f"Failed to read PDF: {e}")
        st.stop()

    if len(resume_text) < 50:
        st.error("Could not extract enough text from the PDF. Make sure it's not a scanned/image-only file.")
        st.stop()

    # ── Step 2: ATS scoring ──────────────────────────────────────────────────
    update_progress(35, "🔍  Calculating ATS score…")
    ats_result = calculate_ats_score(resume_text, jd_text)

    # ── Step 3: AI feedback ──────────────────────────────────────────────────
    update_progress(60, "🤖  Generating AI feedback via Gemini…")
    try:
        ai_feedback = generate_ai_feedback(resume_text, jd_text, ats_result, api_key)
    except Exception as e:
        err = str(e)
        if "API_KEY" in err or "authentication" in err.lower() or "key" in err.lower():
            st.error("❌  Invalid Gemini API key. Please check your key in the sidebar.")
        else:
            st.error(f"❌  Gemini API error: {err}")
        st.stop()

    # ── Step 4: Build PDF report ─────────────────────────────────────────────
    update_progress(85, "📝  Building downloadable PDF report…")
    pdf_bytes = generate_pdf_report(ats_result, ai_feedback)

    update_progress(100, "✅  Analysis complete!")
    status_text.empty()
    progress_bar.empty()

    # ════════════════════════════════════════════════════════════════════════
    # RESULTS DASHBOARD
    # ════════════════════════════════════════════════════════════════════════

    # ── Score row ────────────────────────────────────────────────────────────
    score = ats_result["score"]
    if score >= 75:
        grade, grade_icon, score_cls = "Excellent", "🟢", "score-excellent"
    elif score >= 55:
        grade, grade_icon, score_cls = "Good",      "🟡", "score-good"
    elif score >= 35:
        grade, grade_icon, score_cls = "Average",   "🟠", "score-average"
    else:
        grade, grade_icon, score_cls = "Needs Work","🔴", "score-poor"

    st.markdown(f"""
    <div class="card" style='text-align:center; padding:2rem;'>
        <div class="score-badge {score_cls}">{score}%</div>
        <div style='font-size:1.1rem; color:#aaa; margin-top:8px;'>
            ATS Compatibility Score &nbsp;{grade_icon}&nbsp; <b style='color:#fff;'>{grade}</b>
        </div>
        <div style='margin-top:12px;'>
    """, unsafe_allow_html=True)

    # Visual bar
    st.progress(int(score) / 100)

    st.markdown("</div></div>", unsafe_allow_html=True)

    # ── Metric row ───────────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📊 ATS Score",        f"{score}%")
    m2.metric("✅ Matched Keywords", len(ats_result["matched"]))
    m3.metric("❌ Missing Keywords", len(ats_result["missing"]))
    m4.metric("📄 Resume Words",     len(resume_text.split()))

    st.markdown("<br>", unsafe_allow_html=True)

    # ── PDF Report Download (Right after ATS Score) ──────────────────────────
    st.markdown('<div class="section-title">📥 Download Report</div>', unsafe_allow_html=True)
    _, dl_col, _ = st.columns([2, 1, 2])
    with dl_col:
        st.download_button(
            label="📄  Download PDF Report",
            data=pdf_bytes,
            file_name="resume_analysis_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Keyword panels ───────────────────────────────────────────────────────
    kw_left, kw_right = st.columns(2, gap="large")

    with kw_left:
        st.markdown('<div class="section-title">✅ Matched Skills</div>', unsafe_allow_html=True)
        if ats_result["matched"]:
            chips = " ".join(
                f'<span class="chip chip-green">{k}</span>'
                for k in ats_result["matched"][:40]
            )
            st.markdown(f'<div class="card">{chips}</div>', unsafe_allow_html=True)
        else:
            st.info("No keyword matches found.")

    with kw_right:
        st.markdown('<div class="section-title">❌ Missing Skills</div>', unsafe_allow_html=True)
        if ats_result["missing"]:
            chips = " ".join(
                f'<span class="chip chip-red">{k}</span>'
                for k in ats_result["missing"][:40]
            )
            st.markdown(f'<div class="card">{chips}</div>', unsafe_allow_html=True)
        else:
            st.success("🎉 No critical keywords missing!")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── AI Feedback sections ─────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("""
    <div style='text-align:center; margin-bottom:1.2rem;'>
        <h2 style='color:#9C8FFF; font-size:1.5rem; font-weight:800;'>
            🤖 AI-Powered Analysis
        </h2>
    </div>
    """, unsafe_allow_html=True)

    fb_sections = [
        ("📋 Executive Summary",          "summary",          None),
        ("💪 Strengths",                   "strengths",        "green"),
        ("🛠️ Areas for Improvement",       "improvements",     "orange"),
        ("🏷️ Keywords to Add",             "keywords_to_add",  "purple"),
        ("✍️ Tailored Professional Summary","tailored_summary", "blue"),
    ]

    accent_map = {
        "green":  "#4CAF50",
        "orange": "#FF9800",
        "purple": "#9C8FFF",
        "blue":   "#42A5F5",
        None:     "#6C63FF",
    }

    for title, key, accent in fb_sections:
        content = ai_feedback.get(key, "").strip()
        if not content:
            continue
        color = accent_map[accent]
        st.markdown(f"""
        <div class="card" style="border-left: 3px solid {color};">
            <div class="section-title" style="color:{color};">{title}</div>
            <div class="ai-text">{content}</div>
        </div>
        """, unsafe_allow_html=True)


# ── Empty state ──────────────────────────────────────────────────────────────
else:
    st.markdown("""
    <div style='text-align:center; padding:3rem 0; opacity:0.45;'>
        <div style='font-size:4rem;'>📄</div>
        <div style='font-size:1rem; color:#888; margin-top:12px;'>
            Upload your resume and paste a job description to get started
        </div>
    </div>
    """, unsafe_allow_html=True)

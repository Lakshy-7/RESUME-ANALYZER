# 🎯 AI Resume Analyzer

A production-ready, AI-powered resume analysis tool built with **Streamlit**, **PyMuPDF**, and **Google Gemini**. It compares your resume against any job description, generates an ATS compatibility score, highlights matched/missing skills, and delivers actionable AI improvement suggestions — all exportable as a polished PDF report.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📄 PDF Resume Upload | Drag-and-drop PDF ingestion via PyMuPDF |
| 💼 Job Description Input | Paste any JD for instant comparison |
| 📊 ATS Score | Keyword overlap score (0–100%) with grade |
| ✅ Matched Skills | Keywords present in both resume and JD |
| ❌ Missing Skills | JD keywords absent from your resume |
| 🤖 AI Feedback | Executive summary, strengths, improvements, tailored summary via Gemini |
| 📥 PDF Report | Downloadable professional analysis report |
| 🌑 Dark Modern UI | Responsive, gradient-based dark theme |

---

## 🚀 Quick Start

### 1. Clone / create the project folder

```bash
mkdir resume_analyzer && cd resume_analyzer
# Copy app.py, utils.py, requirements.txt here
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get a free Gemini API key

Visit [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) and create a key — it's free.

### 5. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 📁 Project Structure

```
resume_analyzer/
├── app.py            # Streamlit UI and main application logic
├── utils.py          # Core functions: PDF extraction, ATS scoring, AI feedback, report generation
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## 🛠️ Tech Stack

- **[Streamlit](https://streamlit.io/)** — Web UI framework
- **[PyMuPDF (fitz)](https://pymupdf.readthedocs.io/)** — PDF text extraction
- **[Google Generative AI](https://ai.google.dev/)** — Gemini 1.5 Flash for AI feedback
- **[ReportLab](https://www.reportlab.com/)** — PDF report generation

---

## ⚙️ How It Works

1. **Extract** — `extract_text_from_pdf()` uses PyMuPDF to pull clean text from the uploaded PDF
2. **Keyword Analysis** — `extract_keywords()` tokenises and frequency-ranks words from both texts, filtering stop words
3. **ATS Score** — `calculate_ats_score()` computes keyword overlap ratio with length-based penalties for short resumes
4. **AI Feedback** — `generate_ai_feedback()` sends structured context to Gemini and parses the response into sections
5. **Report** — `generate_pdf_report()` builds a styled ReportLab PDF ready for download

---

## 🔑 API Key Security

- The API key is entered in the sidebar and is **never stored** between sessions
- For production deployment, use `st.secrets` or environment variables:

```toml
# .streamlit/secrets.toml
GEMINI_API_KEY = "AIza..."
```

```python
# In app.py
api_key = st.secrets.get("GEMINI_API_KEY", "")
```

---

## 📦 Dependencies

```
streamlit>=1.35.0
PyMuPDF>=1.24.0
google-generativeai>=0.7.0
reportlab>=4.2.0
```

---

## 📄 License

MIT — free to use and modify for personal and commercial projects.

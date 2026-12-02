import io
import re
import math
from collections import Counter
from datetime import datetime

import pandas as pd
import pdfplumber
import streamlit as st

from utils.resume_fit_model import predict_resume_fit


# ============================================================
# HIRELENS — RESUME SCREENING SYSTEM
# ============================================================

st.set_page_config(
    page_title="HireLens | Resume Screening",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

THEMES = {
    "Aurora": {
        "bg": "#f4f7f1", "panel": "#ffffff", "panel2": "#eaf1e9",
        "text": "#1a2b23", "muted": "#63746a", "accent": "#176b4a",
        "accent2": "#d97855", "border": "#d8e4da", "input": "#fcfefb",
    },
    "Dark": {
        "bg": "#0b1513", "panel": "#10211c", "panel2": "#183129",
        "text": "#ecf5ef", "muted": "#a5bdb1", "accent": "#16885f",
        "accent2": "#f0ad72", "border": "#2b4338", "input": "#12251f",
    },
    "Light": {
        "bg": "#f4f6fb", "panel": "#ffffff", "panel2": "#edf1f8",
        "text": "#172033", "muted": "#596780", "accent": "#6d42d8",
        "accent2": "#087e9e", "border": "#d9e0ed", "input": "#ffffff",
    },
    "Midnight": {
        "bg": "#050816", "panel": "#0c1230", "panel2": "#151d45",
        "text": "#f1f5ff", "muted": "#aab7df", "accent": "#a78bfa",
        "accent2": "#67e8f9", "border": "#27315e", "input": "#0b1028",
    },
    "Emerald": {
        "bg": "#ecfdf5", "panel": "#ffffff", "panel2": "#dff7eb",
        "text": "#123629", "muted": "#4b725e", "accent": "#0f766e",
        "accent2": "#10b981", "border": "#cfe9dc", "input": "#f7fffb",
    },
    "Sunset": {
        "bg": "#fff7ed", "panel": "#ffffff", "panel2": "#ffedd5",
        "text": "#3d2a20", "muted": "#8a5f46", "accent": "#ea580c",
        "accent2": "#f59e0b", "border": "#f7d7ba", "input": "#fffaf5",
    },
    "Ocean": {
        "bg": "#eff8ff", "panel": "#ffffff", "panel2": "#dbeafe",
        "text": "#12314d", "muted": "#476e8d", "accent": "#0f766e",
        "accent2": "#38bdf8", "border": "#cfe3f7", "input": "#f5fbff",
    },
    "Lavender": {
        "bg": "#f5f3ff", "panel": "#ffffff", "panel2": "#ede9fe",
        "text": "#2b1d52", "muted": "#6a5a8c", "accent": "#7c3aed",
        "accent2": "#a78bfa", "border": "#ddd6fe", "input": "#faf7ff",
    },
}

if "hirelens_theme" not in st.session_state:
    st.session_state.hirelens_theme = "Aurora"

if "hirelens_navigation" not in st.session_state:
    st.session_state.hirelens_navigation = "Overview"

if "hirelens_results" not in st.session_state:
    st.session_state.hirelens_results = []

if "hirelens_job_title" not in st.session_state:
    st.session_state.hirelens_job_title = "Data Analyst"


def set_navigation(page):
    st.session_state.hirelens_navigation = page


theme = THEMES.get(st.session_state.hirelens_theme, THEMES["Aurora"])

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {{
      --hl-bg: {theme['bg']};
      --hl-panel: {theme['panel']};
      --hl-panel2: {theme['panel2']};
      --hl-text: {theme['text']};
      --hl-muted: {theme['muted']};
      --hl-accent: {theme['accent']};
      --hl-accent2: {theme['accent2']};
      --hl-border: {theme['border']};
      --hl-input: {theme['input']};
    }}

    html, body, [data-testid="stAppViewContainer"] {{
      background:
        radial-gradient(ellipse at 92% 0%, color-mix(in srgb, var(--hl-accent2) 10%, transparent), transparent 34rem),
        radial-gradient(ellipse at 0% 40%, color-mix(in srgb, var(--hl-accent) 8%, transparent), transparent 38rem),
        var(--hl-bg);
      color: var(--hl-text);
      font-family: 'DM Sans', sans-serif;
    }}

    [data-testid="stMain"] {{ background: transparent; }}
    [data-testid="stMainBlockContainer"] {{
      max-width: 1600px;
      padding-top: 1.75rem;
      padding-bottom: 2.5rem;
      margin: 0 auto;
    }}

    [data-testid="stHeader"] {{ background: transparent; }}

    [data-testid="stSidebar"] {{
      background: linear-gradient(180deg, var(--hl-panel), var(--hl-panel2));
      border-right: 1px solid var(--hl-border);
    }}

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
      color: var(--hl-text) !important;
    }}

    h1, h2, h3, h4 {{
      font-family: 'Space Grotesk', sans-serif;
      color: var(--hl-text);
      letter-spacing: -0.035em;
    }}

    h2 {{
      font-size: 1.8rem;
      margin-bottom: 0.4rem;
    }}

    [data-testid="stSidebar"] h2 {{
      letter-spacing: -0.05em;
    }}

    [data-testid="stMarkdownContainer"] a {{
      color: var(--hl-accent);
    }}

    [data-testid="stMetric"] {{
      background: linear-gradient(145deg, var(--hl-panel), var(--hl-panel2));
      border: 1px solid var(--hl-border);
      border-radius: 20px;
      padding: 18px 20px;
      box-shadow: 0 10px 28px rgba(20, 45, 32, 0.06);
      transition: transform 160ms ease, box-shadow 160ms ease;
    }}

    [data-testid="stMetric"]:hover {{
      transform: translateY(-2px);
      box-shadow: 0 14px 32px rgba(20, 45, 32, 0.1);
    }}

    [data-testid="stMetricLabel"] {{
      color: var(--hl-muted);
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.055em;
      text-transform: uppercase;
    }}

    [data-testid="stMetricValue"] {{
      color: var(--hl-text);
      font-family: 'Space Grotesk', sans-serif;
      letter-spacing: -0.04em;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] {{
      background: var(--hl-panel);
      border-color: var(--hl-border);
      border-radius: 22px;
      box-shadow: 0 12px 32px rgba(20, 45, 32, 0.05);
    }}

    [data-testid="stFileUploader"],
    [data-testid="stTextArea"] textarea,
    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
      background: var(--hl-input);
      color: var(--hl-text);
      border-color: var(--hl-border);
      border-radius: 14px;
    }}

    [data-testid="stFileUploader"] {{
      border: 1px dashed var(--hl-border);
      border-radius: 18px;
      padding: 0.75rem;
      background: var(--hl-panel2);
    }}

    [data-testid="stFileUploaderDropzone"] {{
      border: 1px dashed var(--hl-accent);
      border-radius: 14px;
      background: var(--hl-input);
    }}

    [data-testid="stTextArea"] textarea:focus,
    [data-testid="stTextInput"] input:focus {{
      border-color: var(--hl-accent);
      box-shadow: 0 0 0 2px color-mix(in srgb, var(--hl-accent) 18%, transparent);
    }}

    [data-testid="stWidgetLabel"] p {{
      color: var(--hl-text);
      font-weight: 600;
    }}

    .hl-sidebar-brand {{
      display: flex;
      align-items: center;
      gap: 0.85rem;
      padding: 1.15rem 1rem;
      margin: -1rem -1rem 1.1rem;
      background: linear-gradient(120deg, #064b35, #08784e);
      border-radius: 0 0 16px 0;
      color: white;
      width: calc(100% + 2rem);
      min-height: 5rem;
      box-sizing: border-box;
    }}

    .hl-brand-icon {{
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: grid;
      place-items: center;
      background: rgba(255,255,255,0.18);
      color: white;
      box-shadow: inset 0 0 0 1px rgba(255,255,255,0.18);
    }}

    .hl-brand-copy {{
      display: flex;
      flex-direction: column;
      gap: 0.08rem;
    }}

    .hl-brand-name {{
      font-size: 1.05rem;
      font-weight: 800;
      line-height: 1.1;
      color: white !important;
      letter-spacing: -0.03em;
    }}

    .hl-brand-subtitle {{
      font-size: 0.72rem;
      color: rgba(255,255,255,0.88) !important;
      line-height: 1.35;
    }}

    [data-testid="stSidebar"] [data-testid="stButton"] > button {{
      width: 100%;
      min-height: 2.75rem;
      justify-content: flex-start;
      text-align: left;
      padding: 0.62rem 0.85rem;
      border: 1px solid transparent;
      border-radius: 12px;
      background: transparent;
      color: var(--hl-text);
      box-shadow: none;
      transform: none;
      font-size: 0.98rem;
      font-weight: 600;
    }}

    [data-testid="stSidebar"] [data-testid="stButton"] > button > div {{
      width: 100%;
      justify-content: flex-start;
    }}

    [data-testid="stSidebar"] [data-testid="stButton"] > button:hover {{
      background: color-mix(in srgb, var(--hl-accent) 8%, var(--hl-panel));
      border-color: transparent;
      color: var(--hl-accent);
      box-shadow: none;
      transform: none;
    }}

    [data-testid="stSidebar"] .st-key-sidebar-nav-overview-active [data-testid="stButton"] > button,
    [data-testid="stSidebar"] .st-key-sidebar-nav-screening-active [data-testid="stButton"] > button,
    [data-testid="stSidebar"] .st-key-sidebar-nav-candidates-active [data-testid="stButton"] > button,
    [data-testid="stSidebar"] .st-key-sidebar-nav-reports-active [data-testid="stButton"] > button {{
      background: color-mix(in srgb, var(--hl-accent) 14%, var(--hl-panel));
      color: var(--hl-accent);
      box-shadow: inset 3px 0 0 var(--hl-accent);
      font-weight: 700;
    }}

    [data-testid="stSidebar"] .st-key-sidebar-nav-overview-active [data-testid="stButton"] > button:hover,
    [data-testid="stSidebar"] .st-key-sidebar-nav-screening-active [data-testid="stButton"] > button:hover,
    [data-testid="stSidebar"] .st-key-sidebar-nav-candidates-active [data-testid="stButton"] > button:hover,
    [data-testid="stSidebar"] .st-key-sidebar-nav-reports-active [data-testid="stButton"] > button:hover {{
      color: var(--hl-accent);
      background: color-mix(in srgb, var(--hl-accent) 18%, var(--hl-panel));
    }}

    .hl-page-header {{
      display: flex;
      align-items: center;
      justify-content: flex-start;
      margin: 0 0 1rem;
      padding-left: 0.2rem;
    }}

    .hl-page-title {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      font-size: 1.04rem;
      color: var(--hl-text);
      font-weight: 800;
      letter-spacing: -0.02em;
      padding: 0.58rem 0.9rem;
      border-radius: 12px;
      background: linear-gradient(135deg, color-mix(in srgb, var(--hl-accent) 14%, transparent), color-mix(in srgb, var(--hl-accent2) 12%, transparent));
      border: 1px solid color-mix(in srgb, var(--hl-accent) 20%, var(--hl-border));
    }}

    .hl-hero {{
      position: relative;
      isolation: isolate;
      overflow: hidden;
      background: linear-gradient(125deg, var(--hl-panel), var(--hl-panel2));
      border: 1px solid var(--hl-border);
      border-radius: 28px;
      padding: 38px 40px;
      margin-bottom: 26px;
      box-shadow: 0 18px 48px rgba(20, 45, 32, 0.08);
    }}

    .hl-hero::after {{
      content: "";
      position: absolute;
      z-index: 0;
      top: -150px;
      right: -80px;
      width: 420px;
      height: 420px;
      border-radius: 50%;
      background: radial-gradient(circle, color-mix(in srgb, var(--hl-accent2) 28%, transparent), transparent 68%);
      pointer-events: none;
    }}

    .hl-hero > * {{
      position: relative;
      z-index: 1;
    }}

    .hl-eyebrow {{
      color: var(--hl-accent);
      text-transform: uppercase;
      letter-spacing: 0.16em;
      font-size: 11px;
      font-weight: 700;
      margin-bottom: 12px;
    }}

    .hl-title {{
      font-size: clamp(2.2rem, 4vw, 3.35rem);
      line-height: 1.15;
      font-weight: 700;
      margin: 0 0 14px;
      letter-spacing: -0.055em;
    }}

    .hl-subtitle {{
      color: var(--hl-muted);
      font-size: 1rem;
      line-height: 1.6;
      max-width: 700px;
    }}

    .hl-card {{
      position: relative;
      overflow: hidden;
      background: linear-gradient(150deg, var(--hl-panel), var(--hl-panel2));
      border: 1px solid var(--hl-border);
      border-radius: 20px;
      padding: 22px;
      height: 100%;
      box-shadow: 0 10px 26px rgba(20, 45, 32, 0.05);
      transition: transform 160ms ease, box-shadow 160ms ease;
    }}

    .hl-card:hover {{
      transform: translateY(-3px);
      box-shadow: 0 16px 34px rgba(20, 45, 32, 0.1);
    }}

    .hl-card h3 {{
      color: var(--hl-accent);
      font-size: 1.12rem;
    }}

    .hl-small {{
      color: var(--hl-muted);
      font-size: 0.85rem;
      line-height: 1.6;
    }}

    .hl-pill {{
      display: inline-block;
      padding: 5px 11px;
      border-radius: 999px;
      background: var(--hl-panel2);
      border: 1px solid color-mix(in srgb, var(--hl-accent) 20%, var(--hl-border));
      color: var(--hl-accent);
      font-size: 12px;
      margin: 2px 4px 2px 0;
      font-weight: 600;
    }}

    div.stButton > button {{
      border-radius: 13px;
      border: 1px solid var(--hl-accent);
      background: linear-gradient(120deg, var(--hl-accent), color-mix(in srgb, var(--hl-accent) 78%, var(--hl-accent2)));
      color: white;
      font-weight: 700;
      padding: 0.62rem 1.1rem;
      box-shadow: 0 6px 16px color-mix(in srgb, var(--hl-accent) 22%, transparent);
      transition: transform 140ms ease, filter 140ms ease, box-shadow 140ms ease;
    }}

    div.stButton > button:hover {{
      filter: brightness(1.07);
      border-color: var(--hl-accent2);
      color: white;
      transform: translateY(-1px);
      box-shadow: 0 9px 20px color-mix(in srgb, var(--hl-accent) 28%, transparent);
    }}

    [data-testid="stDownloadButton"] button {{
      border-radius: 13px;
    }}

    [data-testid="stExpander"] {{
      background: var(--hl-panel);
      border: 1px solid var(--hl-border);
      border-radius: 16px;
    }}

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
      border: 1px solid var(--hl-border);
      border-radius: 16px;
      overflow: hidden;
    }}

    [data-testid="stAlert"] {{
      border-radius: 14px;
    }}

    [data-testid="stProgressBar"] > div > div {{
      background: var(--hl-accent);
    }}

    hr {{ border-color: var(--hl-border); opacity: 0.7; }}

    @media (max-width: 640px) {{
      [data-testid="stMainBlockContainer"] {{
        padding: 1.25rem 1rem 2rem;
      }}

      .hl-hero {{
        padding: 26px 22px;
        border-radius: 22px;
      }}

      .hl-title {{
        font-size: 2.15rem;
      }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{
        scroll-behavior: auto !important;
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
      }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# ROLE PROFILES
# ============================================================

ROLE_PROFILES = {
    "Data Analyst": [
        "sql", "excel", "power bi", "tableau", "python", "pandas",
        "numpy", "data visualization", "data cleaning", "statistics",
        "dashboard", "reporting", "data analysis", "business intelligence",
        "etl", "data modeling", "communication", "problem solving",
        "critical thinking",
    ],
    "Data Scientist": [
        "python", "r", "sql", "machine learning", "deep learning",
        "statistics", "pandas", "numpy", "scikit-learn", "tensorflow",
        "pytorch", "data cleaning", "feature engineering", "model evaluation",
        "experimentation", "data visualization", "nlp", "computer vision",
        "communication",
    ],
    "Machine Learning Engineer": [
        "python", "machine learning", "deep learning", "tensorflow",
        "pytorch", "scikit-learn", "model deployment", "mlops",
        "docker", "kubernetes", "api", "cloud", "aws", "azure", "gcp",
        "feature engineering", "data pipelines", "git", "software engineering",
    ],
    "Software Developer": [
        "python", "java", "javascript", "typescript", "c++", "sql",
        "git", "data structures", "algorithms", "api", "testing",
        "debugging", "object oriented programming", "rest", "agile",
        "problem solving",
    ],
    "Web Developer": [
        "html", "css", "javascript", "typescript", "react", "angular",
        "vue", "node.js", "express", "python", "api", "rest", "sql",
        "mongodb", "responsive design", "git", "accessibility", "testing",
    ],
    "Business Analyst": [
        "requirements gathering", "business analysis", "stakeholder management",
        "process mapping", "documentation", "sql", "excel", "power bi",
        "tableau", "user stories", "acceptance criteria", "agile",
        "communication", "problem solving", "data analysis", "reporting",
    ],
    "Digital Marketing Executive": [
        "seo", "sem", "social media marketing", "content marketing",
        "google analytics", "google ads", "meta ads", "email marketing",
        "campaign management", "copywriting", "keyword research",
        "marketing analytics", "communication", "creativity", "lead generation",
    ],
    "Sales Executive": [
        "sales", "lead generation", "crm", "customer relationship management",
        "negotiation", "communication", "presentation", "prospecting",
        "account management", "salesforce", "hubspot", "customer service",
        "target achievement", "relationship building",
    ],
    "HR Executive / Recruiter": [
        "recruitment", "talent acquisition", "candidate screening",
        "interviewing", "onboarding", "human resources", "hr policies",
        "employee engagement", "payroll", "hris", "communication",
        "conflict resolution", "stakeholder management", "documentation",
    ],
    "Accountant / Finance": [
        "accounting", "financial reporting", "bookkeeping", "taxation",
        "accounts payable", "accounts receivable", "reconciliation", "gst",
        "tally", "excel", "financial analysis", "budgeting", "auditing",
        "compliance", "attention to detail",
    ],
    "Teacher / Academic Mentor": [
        "lesson planning", "curriculum development", "classroom management",
        "teaching", "student assessment", "mentoring", "communication",
        "subject knowledge", "learning outcomes", "educational technology",
        "time management", "adaptability",
    ],
    "Content Writer": [
        "content writing", "copywriting", "editing", "proofreading", "seo",
        "research", "storytelling", "grammar", "content strategy",
        "social media", "communication", "wordpress",
    ],
    "Customer Support": [
        "customer service", "customer support", "ticketing systems", "crm",
        "communication", "problem solving", "conflict resolution",
        "troubleshooting", "email support", "phone support", "documentation",
        "time management",
    ],
    "Project Coordinator": [
        "project management", "project coordination", "scheduling",
        "risk management", "stakeholder management", "documentation",
        "budget tracking", "agile", "scrum", "communication", "planning",
        "microsoft project", "jira",
    ],
    "Clinical Data Coordinator": [
        "clinical data management", "clinical trials", "data validation",
        "case report forms", "cdm", "query management", "gcp",
        "medical terminology", "documentation", "quality control",
        "excel", "attention to detail",
    ],
}

ROLE_OPTIONS = list(ROLE_PROFILES.keys()) + ["Other / Custom Role"]

SKILL_ALIASES = {
    "powerbi": "power bi",
    "ms excel": "excel",
    "microsoft excel": "excel",
    "microsoft power bi": "power bi",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "ml": "machine learning",
    "natural language processing": "nlp",
    "search engine optimization": "seo",
    "search engine marketing": "sem",
    "customer relationship management": "crm",
    "human resource management": "human resources",
    "js": "javascript",
    "nodejs": "node.js",
    "c sharp": "c#",
    "dot net": ".net",
}

GENERAL_SKILLS = [
    "communication", "leadership", "teamwork", "problem solving",
    "critical thinking", "time management", "adaptability",
    "attention to detail", "project management", "research",
    "documentation", "presentation", "customer service", "planning",
    "negotiation", "creativity", "analytical thinking",
    "stakeholder management", "data analysis", "reporting", "excel",
    "sql", "python", "java", "javascript", "c++", "c#", ".net",
    "html", "css", "react", "angular", "vue", "node.js", "power bi",
    "tableau", "r", "statistics", "machine learning", "deep learning",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "aws",
    "azure", "gcp", "docker", "kubernetes", "git", "api", "rest",
    "mongodb", "postgresql", "mysql", "seo", "sem", "content marketing",
    "social media marketing", "google analytics", "google ads",
    "recruitment", "talent acquisition", "accounting", "financial reporting",
    "bookkeeping", "taxation", "gst", "tally", "teaching", "lesson planning",
    "curriculum development", "mentoring", "content writing", "copywriting",
    "editing", "proofreading", "crm", "sales", "lead generation",
    "onboarding", "payroll", "hris", "clinical trials",
    "clinical data management", "data validation", "project coordination",
    "risk management", "agile", "scrum", "jira", "data cleaning",
    "data visualization", "dashboard", "business intelligence", "etl",
    "data modeling", "feature engineering", "model deployment", "mlops",
    "requirements gathering", "process mapping", "user stories",
    "acceptance criteria", "customer support", "troubleshooting",
    "email support", "phone support", "financial analysis", "budgeting",
    "auditing", "compliance", "interviewing", "employee engagement",
    "campaign management", "email marketing", "keyword research",
]


# ============================================================
# TEXT AND SKILL FUNCTIONS
# ============================================================

def normalize_text(text):
    text = (text or "").lower()

    for alias, canonical in sorted(
        SKILL_ALIASES.items(),
        key=lambda item: len(item[0]),
        reverse=True,
    ):
        text = re.sub(
            r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])",
            canonical,
            text,
        )

    text = re.sub(r"[\u2010-\u2015]", "-", text)
    text = re.sub(r"[^a-z0-9+#./\s-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def contains_term(text, term):
    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(term.lower())
        + r"(?![a-z0-9])"
    )
    return re.search(pattern, text) is not None


def extract_skills(text, vocabulary):
    normalized = normalize_text(text)
    found = []

    for skill in sorted(set(vocabulary), key=len, reverse=True):
        if contains_term(normalized, normalize_text(skill)):
            found.append(skill)

    return sorted(set(found))


def get_role_skills(role):
    if role == "Other / Custom Role":
        return []
    return ROLE_PROFILES.get(role, [])


def extract_jd_skills(job_description, role):
    profile = get_role_skills(role)
    jd_skills = extract_skills(
        job_description,
        set(GENERAL_SKILLS + profile),
    )
    return jd_skills if jd_skills else profile


# ============================================================
# EXPERIENCE MATCHING
# ============================================================

def extract_required_experience_years(text):
    """Return explicitly stated required experience, or None."""

    text = normalize_text(text)

    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:to|-)\s*\d+(?:\.\d+)?\s*years?",
        r"(?:at least|minimum of|min\.?)\s*(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?experience",
        r"experience\s+(?:of\s+)?(?:at least\s+)?(\d+(?:\.\d+)?)\s*\+?\s*years?",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, IndexError):
                continue

    return None


def extract_candidate_experience_years(text):
    """Estimate experience from explicit resume statements."""

    text = normalize_text(text)

    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+(?:professional\s+)?experience",
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+experience",
        r"experience\s*:\s*(\d+(?:\.\d+)?)\s*\+?\s*years?",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, IndexError):
                continue

    return None


def calculate_experience_match(resume_text, job_description):
    candidate_years = extract_candidate_experience_years(resume_text)
    required_years = extract_required_experience_years(job_description)

    if candidate_years is None or required_years is None:
        return None, candidate_years, required_years

    if required_years <= 0:
        score = 100.0
    else:
        score = min(100.0, candidate_years / required_years * 100.0)

    return round(score, 2), candidate_years, required_years


# ============================================================
# PURE-PYTHON TF-IDF AND COSINE SIMILARITY
# ============================================================

STOPWORDS = set("""
a an the and or but if then of to in on for with by from as at is are was were be
been being this that these those it its into about over under between within their
they them we you your our i he she his her which who what when where how can could
should would will may might must not no do does did have has had also than very more
most such using used use experience experienced role job candidate required requirements
preferred skills skill responsibilities responsibility qualification qualifications
ability abilities knowledge work working team teams company organization position
""".split())


def tokenize(text):
    text = normalize_text(text)
    tokens = re.findall(r"[a-z][a-z0-9+#./-]*", text)

    return [
        token for token in tokens
        if token not in STOPWORDS and len(token) > 1
    ]


def vectorize_tfidf(documents):
    tokenized = [tokenize(doc) for doc in documents]
    document_frequency = Counter()

    for tokens in tokenized:
        document_frequency.update(set(tokens))

    total_docs = max(len(documents), 1)
    vectors = []

    for tokens in tokenized:
        counts = Counter(tokens)
        vector = {}

        for term, count in counts.items():
            tf = 1 + math.log(count)
            idf = math.log(
                1 + total_docs / (1 + document_frequency[term])
            )
            vector[term] = tf * idf

        vectors.append(vector)

    return vectors


def cosine_similarity(vec_a, vec_b):
    if not vec_a or not vec_b:
        return 0.0

    dot = sum(
        value * vec_b.get(term, 0.0)
        for term, value in vec_a.items()
    )

    norm_a = math.sqrt(sum(value * value for value in vec_a.values()))
    norm_b = math.sqrt(sum(value * value for value in vec_b.values()))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def tfidf_similarity(resume_text, job_text):
    vectors = vectorize_tfidf([resume_text, job_text])
    return cosine_similarity(vectors[0], vectors[1])


# ============================================================
# PDF EXTRACTION AND RESULT SCORING
# ============================================================

def extract_pdf_text(uploaded_file):
    try:
        content = uploaded_file.getvalue()
        pages = []

        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                pages.append(page.extract_text() or "")

        text = "\n".join(pages).strip()

        if not text:
            return None, (
                "No selectable text found. This may be a scanned PDF; "
                "OCR is not included in this version."
            )

        return text, None

    except Exception as exc:
        return None, f"Could not read PDF: {exc}"


def make_result(file_name, resume_text, role, custom_role, job_description):
    effective_role = (
        custom_role.strip()
        if role == "Other / Custom Role"
        else role
    )

    role_profile = get_role_skills(role)

    if job_description.strip():
        target_skills = extract_jd_skills(job_description, role)
        similarity_target = job_description + " " + " ".join(role_profile)
        target_source = "Job description + role context"
    else:
        target_skills = role_profile
        similarity_target = (
            " ".join(role_profile) if role_profile else effective_role
        )
        target_source = "Role profile fallback"

    resume_skills = extract_skills(
        resume_text,
        set(GENERAL_SKILLS + target_skills),
    )

    matched = sorted(set(resume_skills).intersection(target_skills))
    missing = sorted(set(target_skills).difference(resume_skills))

    skill_match = (
        100.0 * len(matched) / len(set(target_skills))
        if target_skills else 0.0
    )

    similarity = 100.0 * tfidf_similarity(
        resume_text,
        similarity_target,
    )

    experience_match, candidate_years, required_years = (
        calculate_experience_match(resume_text, job_description)
    )

    fit_prediction = None
    prediction_probability = None
    if job_description.strip():
        fit_result = predict_resume_fit(resume_text, job_description)
        fit_prediction = fit_result["label"]
        prediction_probability = fit_result["confidence"] * 100.0
        probabilities = fit_result["probabilities"]
        relevance = (
            100.0 * probabilities.get("Good Fit", 0.0)
            + 50.0 * probabilities.get("Potential Fit", 0.0)
        )
    else:
        if experience_match is not None:
            relevance = (
                0.60 * skill_match
                + 0.25 * similarity
                + 0.15 * experience_match
            )
        else:
            relevance = 0.70 * skill_match + 0.30 * similarity

    relevance = max(0.0, min(100.0, relevance))

    return {
        "candidate": file_name.rsplit(".", 1)[0],
        "file_name": file_name,
        "role": effective_role or "Custom Role",
        "resume_text": resume_text,
        "resume_skills": resume_skills,
        "target_skills": target_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "skill_match": round(skill_match, 2),
        "similarity": round(similarity, 2),
        "experience_match": experience_match,
        "candidate_experience_years": candidate_years,
        "required_experience_years": required_years,
        "fit_prediction": fit_prediction,
        "prediction_probability": (
            round(prediction_probability, 2)
            if prediction_probability is not None else None
        ),
        "score": round(relevance, 2),
        "target_source": target_source,
        "scoring_method": (
            "Learned resume-job fit model"
            if fit_prediction is not None
            else "Role-profile heuristic (no job description)"
        ),
    }


def score_label(score):
    if score >= 75:
        return "Strong Match"
    if score >= 50:
        return "Potential Match"
    return "Low Match"


def make_csv(results):
    rows = []

    for item in results:
        rows.append({
            "Candidate": item["candidate"],
            "File": item["file_name"],
            "Role": item["role"],
            "Expected Fit Score (%)": item["score"],
            "Predicted Fit": (
                item["fit_prediction"]
                if item.get("fit_prediction") is not None
                else score_label(item["score"])
            ),
            "Top Class Probability (%)": (
                item["prediction_probability"]
                if item.get("prediction_probability") is not None
                else "N/A"
            ),
            "Skill Match (%)": item["skill_match"],
            "Text Similarity (%)": item["similarity"],
            "Experience Match (%)": (
                item["experience_match"]
                if item.get("experience_match") is not None
                else "N/A"
            ),
            "Candidate Experience (Years)": (
                item.get("candidate_experience_years")
                if item.get("candidate_experience_years") is not None
                else "N/A"
            ),
            "Required Experience (Years)": (
                item.get("required_experience_years")
                if item.get("required_experience_years") is not None
                else "N/A"
            ),
            "Scoring Method": item["scoring_method"],
            "Matched Skills": ", ".join(item["matched_skills"]),
            "Missing Skills": ", ".join(item["missing_skills"]),
        })

    return pd.DataFrame(rows)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div class="hl-sidebar-brand">
          <div class="hl-brand-icon">
            <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
              <circle cx="8.1" cy="8.1" r="5" fill="none" stroke="white" stroke-width="1.8"/>
              <path d="M12.4 12.4 L17 17" fill="none" stroke="white" stroke-width="1.8" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="hl-brand-copy">
            <div class="hl-brand-name">HireLens</div>
            <div class="hl-brand-subtitle">Recruitment Intelligence</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav_items = [
        ("Overview", "home", "overview"),
        ("Resume Screening", "description", "screening"),
        ("Candidates", "groups", "candidates"),
        ("Reports & Analytics", "bar_chart", "reports"),
    ]
    valid_pages = {label for label, _, _ in nav_items}
    if st.session_state.hirelens_navigation not in valid_pages:
        st.session_state.hirelens_navigation = "Overview"

    for label, icon, key_name in nav_items:
        is_active = st.session_state.hirelens_navigation == label
        container_key = f"sidebar-nav-{key_name}{'-active' if is_active else ''}"

        with st.container(key=container_key):
            st.button(
                label,
                key=f"navigate-{key_name}",
                icon=f":material/{icon}:",
                type="primary" if is_active else "secondary",
                on_click=set_navigation,
                args=(label,),
                width="stretch",
            )

page = st.session_state.hirelens_navigation
results = st.session_state.hirelens_results


# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":
    st.markdown(
        '<div class="hl-page-header"><div class="hl-page-title">Overview</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="hl-hero">
          <div class="hl-eyebrow">Recruitment intelligence workspace</div>
          <div class="hl-title">Find the right fit.<br>Across every domain.</div>
          <div class="hl-subtitle">
            HireLens compares resumes against a job role and job description,
            surfaces relevant skills, and creates a transparent candidate shortlist.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Candidates analyzed", len(results))

    with col2:
        average = (
            sum(r["score"] for r in results) / len(results)
            if results else None
        )
        st.metric(
            "Average fit score",
            f"{average:.1f}%" if average is not None else "—",
        )

    with col3:
        top = (
            max(results, key=lambda r: r["score"])["candidate"]
            if results else "—"
        )
        st.metric("Top candidate", top)

    st.markdown("### Workflow")
    cards = st.columns(3)

    with cards[0]:
        st.markdown(
            '<div class="hl-card"><h3>01 · Define role</h3>'
            '<p class="hl-small">Select a predefined job role or enter a custom title. '
            'Add a job description to tailor the requirements.</p></div>',
            unsafe_allow_html=True,
        )

    with cards[1]:
        st.markdown(
            '<div class="hl-card"><h3>02 · Screen resumes</h3>'
            '<p class="hl-small">Upload PDF resumes. HireLens extracts text, detects '
            'relevant skills, and computes a relevance score.</p></div>',
            unsafe_allow_html=True,
        )

    with cards[2]:
        st.markdown(
            '<div class="hl-card"><h3>03 · Review shortlist</h3>'
            '<p class="hl-small">Compare candidates, inspect matched and missing skills, '
            'and export results as CSV.</p></div>',
            unsafe_allow_html=True,
        )

    if st.button("Start screening", use_container_width=True):
        set_navigation("Resume Screening")
        st.rerun()

    if results:
        st.markdown("### Recent screening results")
        df = make_csv(sorted(results, key=lambda r: r["score"], reverse=True))
        st.dataframe(df.head(5), use_container_width=True, hide_index=True)


# ============================================================
# RESUME SCREENING
# ============================================================

elif page == "Resume Screening":
    st.markdown(
        '<div class="hl-page-header"><div class="hl-page-title">Resume Screening</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hl-subtitle">Choose the target role first. The role guides '
        'skill detection; provide a job description for the learned fit model.</p>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("### 1. Define the position")

        role = st.selectbox(
            "Job role",
            ROLE_OPTIONS,
            index=ROLE_OPTIONS.index("Data Analyst"),
            key="screening_role",
            help="Choose a role or select Other / Custom Role to enter any title.",
        )

        custom_role = ""

        if role == "Other / Custom Role":
            custom_role = st.text_input(
                "Custom job title",
                placeholder="e.g. Sustainability Consultant, UX Researcher, Lab Technician",
                key="screening_custom_role",
            )

        elif role in ROLE_PROFILES:
            st.markdown("**Role vocabulary includes:**")
            st.markdown(
                " ".join(
                    f'<span class="hl-pill">{skill}</span>'
                    for skill in ROLE_PROFILES[role]
                ),
                unsafe_allow_html=True,
            )

        job_description = st.text_area(
            "Job description (recommended for model prediction)",
            height=180,
            placeholder=(
                "Paste the full job description: responsibilities, required skills, "
                "qualifications, and experience..."
            ),
            key="screening_job_description",
        )

        if not job_description.strip():
            if role == "Other / Custom Role":
                st.warning(
                    "Add a job description for a custom role. Without it, HireLens "
                    "has no predefined skill profile to use."
                )
            else:
                st.info(
                    "No job description entered. HireLens will use the selected role's "
                    "built-in starter skill profile. For more accurate results, paste "
                    "the actual job description."
                )

    with st.container(border=True):
        st.markdown("### 2. Upload resumes")

        uploaded_files = st.file_uploader(
            "Upload one or more PDF resumes",
            type=["pdf"],
            accept_multiple_files=True,
            help="Text-based PDFs are supported. Scanned/image-only PDFs require OCR.",
            key="screening_files",
        )

        st.caption(
            "Privacy note: files are processed by this Streamlit app for this session. "
            "Review your deployment setup before using real candidate data."
        )
        st.caption(
            "Model predictions are advisory and based on general resume–job examples. "
            "Review candidates yourself; scores are not validated hiring decisions."
        )

    analyze_col, clear_col = st.columns([2, 1])

    with analyze_col:
        analyze_clicked = st.button(
            "Analyze resumes",
            type="primary",
            use_container_width=True,
        )

    with clear_col:
        clear_clicked = st.button(
            "Clear saved results",
            use_container_width=True,
        )

    if clear_clicked:
        st.session_state.hirelens_results = []
        st.success("Saved results cleared.")
        st.rerun()

    if analyze_clicked:
        if not uploaded_files:
            st.error("Upload at least one PDF resume before analyzing.")

        elif role == "Other / Custom Role" and not custom_role.strip():
            st.error("Enter a custom job title.")

        elif role == "Other / Custom Role" and not job_description.strip():
            st.error(
                "For a custom role, paste a job description so HireLens can identify "
                "the role requirements."
            )

        else:
            new_results = []
            errors = []
            progress = st.progress(0, text="Preparing resume analysis...")

            for index, uploaded in enumerate(uploaded_files):
                resume_text, error = extract_pdf_text(uploaded)

                if error:
                    errors.append((uploaded.name, error))
                else:
                    new_results.append(
                        make_result(
                            uploaded.name,
                            resume_text,
                            role,
                            custom_role,
                            job_description,
                        )
                    )

                progress.progress(
                    (index + 1) / len(uploaded_files),
                    text=f"Processed {index + 1} of {len(uploaded_files)} PDFs",
                )

            progress.empty()

            if new_results:
                st.session_state.hirelens_results = sorted(
                    new_results,
                    key=lambda item: item["score"],
                    reverse=True,
                )

                st.session_state.hirelens_job_title = (
                    custom_role.strip()
                    if role == "Other / Custom Role"
                    else role
                )

                st.success(
                    f"Analyzed {len(new_results)} resume(s) for "
                    f"{st.session_state.hirelens_job_title}."
                )

            for filename, error in errors:
                st.warning(f"{filename}: {error}")

            if not new_results and errors:
                st.error(
                    "No resumes could be analyzed. Check whether the PDFs contain "
                    "selectable text."
                )

            st.rerun()

    results = st.session_state.hirelens_results

    if results:
        st.divider()
        st.markdown("### Screening results")
        st.caption(
            f"Target role: {results[0]['role']} · Ranked by expected fit score"
        )

        df = make_csv(results)
        m1, m2, m3 = st.columns(3)

        m1.metric("Resumes analyzed", len(results))
        m2.metric(
            "Average fit score",
            f"{sum(r['score'] for r in results) / len(results):.2f}%",
        )
        m3.metric(
            "Predicted good fits",
            sum(1 for r in results if r.get("fit_prediction") == "Good Fit"),
        )

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇ Download screening results (CSV)",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"hirelens_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.markdown("### Candidate details")

        for rank, item in enumerate(results, start=1):
            with st.expander(
                f"#{rank} · {item['candidate']} — {item['score']:.2f}% · "
                f"{item.get('fit_prediction') or score_label(item['score'])}"
            ):
                a, b, c, d = st.columns(4)

                a.metric("Expected fit score", f"{item['score']:.2f}%")
                b.metric(
                    "Predicted fit",
                    item.get("fit_prediction") or "No job description",
                )
                c.metric("Skill match", f"{item['skill_match']:.2f}%")

                experience = item.get("experience_match")
                d.metric(
                    "Top class probability",
                    (
                        f"{item['prediction_probability']:.2f}%"
                        if item.get("prediction_probability") is not None
                        else "N/A"
                    ),
                )
                st.caption(
                    f"Text similarity: {item['similarity']:.2f}% · Experience "
                    f"match: {experience:.2f}%"
                    if experience is not None
                    else f"Text similarity: {item['similarity']:.2f}% · "
                    "Experience match: N/A"
                )

                candidate_years = item.get("candidate_experience_years")
                required_years = item.get("required_experience_years")

                if candidate_years is not None or required_years is not None:
                    st.caption(
                        "Experience stated in resume: "
                        + (
                            f"{candidate_years:g} years"
                            if candidate_years is not None else "not detected"
                        )
                        + " · Required in job description: "
                        + (
                            f"{required_years:g} years"
                            if required_years is not None else "not detected"
                        )
                    )

                st.markdown("**Matched skills**")

                if item["matched_skills"]:
                    st.markdown(
                        " ".join(
                            f'<span class="hl-pill">{s}</span>'
                            for s in item["matched_skills"]
                        ),
                        unsafe_allow_html=True,
                    )
                else:
                    st.write("No recognized target skills found in the resume.")

                st.markdown("**Skills to review / not detected**")

                if item["missing_skills"]:
                    st.markdown(
                        " ".join(
                            f'<span class="hl-pill">{s}</span>'
                            for s in item["missing_skills"]
                        ),
                        unsafe_allow_html=True,
                    )
                else:
                    st.write("All recognized target skills were detected.")

                st.caption(f"Requirements source: {item['target_source']}")

        st.caption(
            "With a job description, ranking uses the learned classifier's expected fit "
            "score (No Fit = 0, Potential Fit = 50, Good Fit = 100). Without one, the "
            "app uses its role-profile heuristic instead. Probabilities are not calibrated "
            "and scores are not hiring decisions."
        )


# ============================================================
# CANDIDATES
# ============================================================

elif page == "Candidates":
    st.markdown(
        '<div class="hl-page-header"><div class="hl-page-title">Candidates</div></div>',
        unsafe_allow_html=True,
    )

    if not results:
        st.info(
            "No candidates analyzed yet. Go to Resume Screening to upload PDF resumes."
        )

        if st.button("Open Resume Screening"):
            set_navigation("Resume Screening")
            st.rerun()

    else:
        selected = st.selectbox(
            "Select candidate",
            [r["candidate"] for r in results],
        )
        item = next(r for r in results if r["candidate"] == selected)

        st.markdown(f"### {item['candidate']}")
        st.caption(
            f"Target role: {item['role']} · "
            f"{item.get('fit_prediction') or score_label(item['score'])}"
        )

        x, y, z = st.columns(3)
        x.metric("Expected fit score", f"{item['score']:.2f}%")
        y.metric("Skill match", f"{item['skill_match']:.2f}%")
        z.metric(
            "Top class probability",
            (
                f"{item['prediction_probability']:.2f}%"
                if item.get("prediction_probability") is not None
                else "N/A"
            ),
        )
        st.caption(f"Text similarity: {item['similarity']:.2f}%")

        experience = item.get("experience_match")
        st.metric(
            "Experience match",
            f"{experience:.2f}%" if experience is not None else "N/A",
        )

        st.markdown("#### Skills detected in resume")
        st.write(
            ", ".join(item["resume_skills"])
            if item["resume_skills"]
            else "No skills from the current vocabulary were detected."
        )

        left, right = st.columns(2)

        with left:
            st.markdown("#### Matched target skills")
            st.write(
                ", ".join(item["matched_skills"])
                if item["matched_skills"] else "None detected"
            )

        with right:
            st.markdown("#### Missing / not detected target skills")
            st.write(
                ", ".join(item["missing_skills"])
                if item["missing_skills"] else "None"
            )

        with st.expander("View extracted resume text"):
            resume_text = item["resume_text"]
            st.text(
                resume_text[:15000]
                + (
                    "\n\n[Text truncated for display]"
                    if len(resume_text) > 15000 else ""
                )
            )


# ============================================================
# REPORTS
# ============================================================

elif page == "Reports & Analytics":
    st.markdown(
        '<div class="hl-page-header"><div class="hl-page-title">Reports & Analytics</div></div>',
        unsafe_allow_html=True,
    )


    if not results:
        st.info("Analyze resumes first to generate reports.")

        if st.button("Start screening from Reports"):
            set_navigation("Resume Screening")
            st.rerun()

    else:
        df = make_csv(results)

        avg_score = sum(r["score"] for r in results) / len(results)
        avg_skill = sum(r["skill_match"] for r in results) / len(results)
        avg_similarity = sum(r["similarity"] for r in results) / len(results)

        experience_values = [
            r["experience_match"]
            for r in results
            if r.get("experience_match") is not None
        ]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Candidates", len(results))
        c2.metric("Avg. fit score", f"{avg_score:.2f}%")
        c3.metric("Avg. skill match", f"{avg_skill:.2f}%")
        c4.metric("Avg. text similarity", f"{avg_similarity:.2f}%")

        if experience_values:
            st.metric(
                "Average experience match",
                f"{sum(experience_values) / len(experience_values):.2f}%",
            )

        st.markdown("### Candidate fit scores")
        chart_df = df.set_index("Candidate")[
            ["Expected Fit Score (%)", "Skill Match (%)", "Text Similarity (%)"]
        ]
        st.bar_chart(chart_df, use_container_width=True)

        st.markdown("### Predicted fit distribution")
        category_counts = (
            df["Predicted Fit"].value_counts()
            .rename_axis("Fit")
            .to_frame("Candidates")
        )
        st.bar_chart(category_counts, use_container_width=True)

        st.markdown("### Detailed report")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇ Download full report (CSV)",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"hirelens_report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.caption(
            "Reports show model predictions and scores for this screening run. "
            "They are not validated measures of job performance or hiring decisions."
        )

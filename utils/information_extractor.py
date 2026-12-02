
import re

from sklearn.feature_extraction.text import TfidfVectorizer


EDUCATION_KEYWORDS = [
    "phd",
    "doctor of philosophy",
    "m.sc",
    "msc",
    "m.tech",
    "mtech",
    "mca",
    "b.sc",
    "bsc",
    "b.tech",
    "btech",
    "bca",
    "bachelor",
    "master",
    "data science",
    "computer science",
    "information technology",
    "mba",
    "bachelor of technology",
    "master of science"
]

EXPERIENCE_KEYWORDS = [
    "intern",
    "internship",
    "work experience",
    "professional experience",
    "years of experience",
    "year of experience",
    "worked as",
    "developer",
    "engineer",
    "analyst",
    "research assistant",
    "researcher",
    "employment"
]


def extract_education(text):
    """Find education-related terms in resume text."""
    text_lower = text.lower()
    found = []

    for keyword in EDUCATION_KEYWORDS:
        if keyword in text_lower:
            found.append(keyword)

    return list(dict.fromkeys(found))


def extract_experience(text):
    """Find experience-related terms in resume text."""
    text_lower = text.lower()
    found = []

    for keyword in EXPERIENCE_KEYWORDS:
        if keyword in text_lower:
            found.append(keyword)

    # Find explicit experience durations, e.g. 2 years experience
    durations = re.findall(
        r"\b\d+(?:\.\d+)?\s*\+?\s*years?\b",
        text_lower
    )

    found.extend(durations)

    return list(dict.fromkeys(found))


def extract_keywords(resume_text, job_description, top_n=15):
    """Extract important shared vocabulary from resume and job description."""
    documents = [resume_text, job_description]

    if not resume_text.strip() or not job_description.strip():
        return []

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=1000
    )

    try:
        vectors = vectorizer.fit_transform(documents)
    except ValueError:
        return []

    terms = vectorizer.get_feature_names_out()
    resume_scores = vectors[0].toarray().flatten()
    jd_scores = vectors[1].toarray().flatten()

    # Prioritize terms that are important in both documents.
    combined_scores = resume_scores * jd_scores

    ranked_indices = combined_scores.argsort()[::-1]

    keywords = []

    for index in ranked_indices:
        if combined_scores[index] <= 0:
            break

        keywords.append(terms[index])

        if len(keywords) >= top_n:
            break

    return keywords

import re


SKILLS = [
    "python",
    "java",
    "c++",
    "sql",
    "aws",
    "docker",
    "machine learning",
    "deep learning",
    "data analysis",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "react",
    "javascript"
]


def _normalize_skill_value(value):
    if value is None:
        return ""

    value = str(value).lower()
    value = re.sub(r"[\u2010-\u2015]", "-", value)
    value = re.sub(r"[^a-z0-9+#./\s-]", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _contains_skill(text, skill):
    normalized_text = _normalize_skill_value(text)
    normalized_skill = _normalize_skill_value(skill)

    if not normalized_skill:
        return False

    pattern = r"(?<![a-z0-9])" + re.escape(normalized_skill) + r"(?![a-z0-9])"
    return re.search(pattern, normalized_text) is not None


def extract_skills(text):
    if text is None:
        return []

    found_skills = []

    for skill in SKILLS:
        if _contains_skill(text, skill):
            found_skills.append(skill)

    return found_skills


def calculate_skill_match(
    resume_skills,
    jd_skills
):

    if not jd_skills:
        return 0

    matched_skills = set(resume_skills).intersection(set(jd_skills))

    return len(matched_skills) / len(set(jd_skills))


def get_missing_skills(
    resume_skills,
    jd_skills
):

    return sorted(set(jd_skills) - set(resume_skills))

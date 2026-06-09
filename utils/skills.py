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


def extract_skills(text):

    text = text.lower()

    found_skills = []

    for skill in SKILLS:

        if skill in text:
            found_skills.append(skill)

    return found_skills

def calculate_skill_match(
    resume_skills,
    jd_skills
):

    if len(jd_skills) == 0:
        return 0

    matched_skills = set(
        resume_skills
    ).intersection(
        set(jd_skills)
    )

    return (
        len(matched_skills)
        /
        len(jd_skills)
    )     

def get_missing_skills(
    resume_skills,
    jd_skills
):

    missing_skills = list(
        set(jd_skills)
        -
        set(resume_skills)
    )

    return missing_skills
        
import pandas as pd
import streamlit as st
import tempfile
import pandas as pd

from utils.pdf_parser import extract_text_from_pdf
from utils.preprocess import clean_text
from utils.similarity import calculate_similarity
from utils.skills import (
    extract_skills,
    calculate_skill_match,
    get_missing_skills
)

st.title("Resume Screening System")

uploaded_files = st.file_uploader(
    "Upload Resumes",
    type=["pdf"],
    accept_multiple_files=True
)

job_description = st.text_area(
    "Paste Job Description"
)

if st.button("Analyze"):

    if not uploaded_files:
        st.error("Please upload at least one resume.")

    elif not job_description:
        st.error("Please enter a Job Description.")

    else:

        results = []

        jd_text = clean_text(job_description)

        jd_skills = extract_skills(
            jd_text
        )

        for uploaded_file in uploaded_files:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:

                temp_file.write(
                    uploaded_file.read()
                )

                temp_path = temp_file.name

            resume_text = extract_text_from_pdf(
                temp_path
            )

            resume_text = clean_text(
                resume_text
            )

            skills = extract_skills(
                resume_text
            )

            skill_match_score = calculate_skill_match(
                skills,
                jd_skills
            )

            missing_skills = get_missing_skills(
            skills,
            jd_skills
            )

            tfidf_score = calculate_similarity(
                resume_text,
                jd_text
            )

            final_score = (
                0.7 * skill_match_score
                +
                0.3 * tfidf_score
            )

            results.append({
                "Resume": uploaded_file.name,
                "Score": round(
                    final_score * 100,
                    2
                ),
                "Skill Match": round(
                    skill_match_score * 100,
                    2
                ),
                "TF-IDF Score": round(
                    tfidf_score * 100,
                    2
                ),
                "Skills": ", ".join(skills),
                "Missing Skills": ", ".join(missing_skills)
            })

            results.sort(
            key=lambda x: x["Score"],
            reverse=True
        )

        df = pd.DataFrame(results)

        st.success(
            "Analysis Complete!"
        )

        st.subheader(
            "Candidate Rankings"
        )

        for idx, result in enumerate(
            results,
            start=1
        ):

            st.write(
                f"{idx}. {result['Resume']} → {result['Score']}%"
            )

        st.subheader(
            "Detailed Results"
        )

        for result in results:

            st.write("---")

            st.write(
                f"**Resume:** {result['Resume']}"
            )

            st.write(
                f"**Final Score:** {result['Score']}%"
            )

            st.write(
                f"**Skill Match:** {result['Skill Match']}%"
            )

            st.write(
                f"**TF-IDF Score:** {result['TF-IDF Score']}%"
            )

            st.write(
                f"**Skills Found:** {result['Skills']}"
            )

            st.write(
                f"**Missing Skills:** {result['Missing Skills']}"
            )

        csv = df.to_csv(
            index=False
        )

        st.download_button(
            label="Download Results CSV",
            data=csv,
            file_name="resume_results.csv",
            mime="text/csv"
        )
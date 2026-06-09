# Resume Screening System (ATS)

🔗 Live Demo: https://resume-screening-system-1818.streamlit.app/

📂 GitHub Repository: https://github.com/anshRaj18/Resume-Screening-System

An AI-powered Resume Screening System that automatically evaluates resumes against a Job Description (JD) using Natural Language Processing (NLP) techniques.

The system extracts text from PDF resumes, identifies relevant skills, calculates resume-job matching scores, highlights missing skills, and ranks candidates based on their suitability for a role.

---

## Features

* Upload one or multiple PDF resumes
* Extract text from resumes using PDF parsing
* Clean and preprocess resume content
* Extract technical skills from resumes and job descriptions
* Calculate skill match percentage
* Compute semantic similarity using TF-IDF and Cosine Similarity
* Identify missing skills required for the role
* Rank candidates automatically
* Export results as CSV
* Interactive web interface built with Streamlit

---

## Tech Stack

### Programming Language

* Python

### Libraries

* Streamlit
* Pandas
* NumPy
* Scikit-learn
* PDFPlumber
* NLTK
* OpenPyXL

### Concepts Used

* Natural Language Processing (NLP)
* TF-IDF Vectorization
* Cosine Similarity
* Text Preprocessing
* Skill Matching Algorithms
* Candidate Ranking

---

## Project Structure

```text
Resume-Screening-System/
│
├── app.py
├── requirements.txt
├── README.md
│
├── utils/
│   ├── pdf_parser.py
│   ├── preprocess.py
│   ├── similarity.py
│   └── skills.py
│
└── .gitignore
```

## How It Works

### Step 1: Upload Resume(s)

Users upload one or more PDF resumes.

### Step 2: Enter Job Description

Paste the job description into the application.

### Step 3: Resume Processing

The system:

* Extracts text from PDFs
* Cleans and preprocesses text
* Extracts skills from resumes and job descriptions

### Step 4: Scoring

The final score is calculated using:

```text
Final Score =
70% Skill Match Score
+
30% TF-IDF Similarity Score
```

### Step 5: Candidate Ranking

Candidates are ranked based on their final score.

### Step 6: Skill Gap Analysis

The system displays:

* Skills found in the resume
* Missing skills from the job description

---

## Installation

Clone the repository:

```bash
git clone https://github.com/anshRaj18/Resume-Screening-System.git
```

Move into the project directory:

```bash
cd Resume-Screening-System
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment:

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

---

## Example Output

The application provides:

* Final ATS Score
* Skill Match Percentage
* TF-IDF Similarity Score
* Missing Skills
* Candidate Rankings
* CSV Export

---

## Future Improvements

* Sentence Transformer Embeddings
* BERT-based Semantic Matching
* Resume Recommendation Engine
* Interview Question Generator
* LLM-based Resume Feedback
* Automated Resume Improvement Suggestions

---

## Author

Ansh Raj

B.Tech, Electronics and Instrumentation Engineering

National Institute of Technology Agartala

Interested in Artificial Intelligence, Machine Learning, NLP, and Software Development.

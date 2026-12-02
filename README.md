# HireLens – AI-Based Resume Screening and Candidate Ranking System

\<p align="center">   \<strong>An NLP-Based Application for Resume Analysis, Skill Matching and Candidate Ranking\</strong> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.x-blue?logo=python](https://img.shields.io/badge/Python-3.x-blue?logo=python)" alt="Python">   \<img src="[https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit)" alt="Streamlit">   \<img src="[https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange?logo=scikitlearn](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange?logo=scikitlearn)" alt="Scikit-learn">   \<img src="[https://img.shields.io/badge/Project-MSc%20Data%20Science-purple](https://img.shields.io/badge/Project-MSc%20Data%20Science-purple)" alt="MSc Data Science"> \</p>

## Overview

**HireLens** is an AI-powered resume screening application developed as an M.Sc. Data Science group mini-project.

The application helps simplify the initial recruitment screening process by evaluating multiple resumes against a given Job Description (JD). It uses Natural Language Processing (NLP), text preprocessing, skill extraction and machine learning techniques to identify relevant candidate information and calculate resume-job matching scores.

HireLens extracts information from PDF resumes, identifies relevant and missing skills, evaluates candidate-job compatibility and ranks applicants based on their matching scores.

The application provides recruiters with a structured way to compare candidates and supports preliminary recruitment decisions.

## Project Information

| Detail               | Information                            |
| -------------------- | -------------------------------------- |
| Project Name         | HireLens                               |
| Project Type         | Group Mini-Project                     |
| Domain               | Data Science, NLP and Machine Learning |
| Programming Language | Python                                 |
| Framework            | Streamlit                              |
| Course               | M.Sc. Data Science                     |
| Submitted To         | Dr. Sneha N.                           |
| Academic Year        | 2026–2027                              |

## Live Demo and Repository

- **Live Application:** [https://resume-screening-system-1818.streamlit.app/](https://resume-screening-system-1818.streamlit.app/)
- **GitHub Repository:** [https://github.com/kashishbamania96-dev/HireLens](https://github.com/kashishbamania96-dev/HireLens)

*Note: The live demo URL should be updated if the latest HireLens version is deployed at a different address.*

---

## Key Features

- **Multiple Resume Upload:** Upload one or multiple PDF resumes for screening.
- **PDF Text Extraction:** Extract textual information from uploaded resumes.
- **Text Preprocessing:** Clean and prepare extracted text for analysis.
- **Skill Extraction:** Identify relevant technical skills from resumes and job descriptions.
- **Skill Matching:** Calculate the percentage of required skills found in a candidate's resume.
- **TF-IDF Analysis:** Compare resume and job-description text using TF-IDF features.
- **Machine Learning Classification:** Predict candidate fit categories using a trained Logistic Regression model.
- **Missing Skill Identification:** Highlight skills required by the job description but not found in the resume.
- **Candidate Ranking:** Rank candidates based on their final fit scores.
- **Results Dashboard:** Present candidate screening information in an organized interface.
- **CSV Export:** Export screening results for further analysis.

## Technology Stack

### Programming Language

- Python

### Framework

- Streamlit

### Libraries

| Technology   | Purpose                                 |
| ------------ | --------------------------------------- |
| Python       | Core programming language               |
| Streamlit    | Interactive web application             |
| Pandas       | Data manipulation and analysis          |
| NumPy        | Numerical operations                    |
| Scikit-learn | Machine learning and text vectorization |
| PDFPlumber   | PDF text extraction                     |
| NLTK         | Natural Language Processing utilities   |
| OpenPyXL     | Spreadsheet-related operations          |

### Concepts Used

- Natural Language Processing (NLP)
- Text Preprocessing
- TF-IDF Vectorization
- Cosine Similarity
- Logistic Regression
- Skill Extraction
- Skill Matching
- Classification
- Candidate Ranking

---

## How HireLens Works

The application follows a structured resume-screening workflow.

### Step 1: Select a Job Role

The user selects the relevant job role. The application uses the corresponding role-specific skill vocabulary for skill identification.

### Step 2: Enter Job Description

The recruiter can provide a job description to define the required qualifications and skills for candidate evaluation.

### Step 3: Upload PDF Resumes

Users upload one or multiple candidate resumes in PDF format.

### Step 4: Resume Text Extraction

The application extracts readable text from the uploaded PDF files using PDF parsing functionality.

### Step 5: Text Preprocessing

The extracted text is cleaned and prepared for further processing using text preprocessing techniques.

### Step 6: Skill Extraction

The application identifies relevant skills from candidate resumes and the job description using a predefined skill vocabulary.

### Step 7: Candidate Scoring

When a job description is provided, the trained three-class Logistic Regression model predicts one of the following categories:

- **Good Fit**
- **Potential Fit**
- **No Fit**

The model uses TF-IDF features to compare resume and job-description content.

### Step 8: Candidate Ranking

Candidates are ranked based on their calculated final fit scores.

### Step 9: Skill Gap Analysis

The application identifies:

- Skills present in the resume.
- Skills required by the job description.
- Missing skills that may need improvement.

### Step 10: Results and Export

The application displays candidate screening results and supports exporting the results as a CSV file.

---

## Scoring Methodology

HireLens combines skill matching and TF-IDF similarity to calculate an overall candidate relevance score.

### 1. Skill Match Percentage

The skill match percentage measures how many required job-description skills are identified in a candidate's resume.

**Formula:**

```text
Skill Match (%) =
(Matched Resume Skills / Job Description Skills) × 100
```

### 2. TF-IDF Similarity

TF-IDF (Term Frequency–Inverse Document Frequency) converts textual information into numerical features.

Cosine similarity measures the similarity between the resume and job-description vectors.

**Formula:**

```text
Cosine Similarity =
(A · B) / (||A|| × ||B||)
```

### 3. Weighted Final Score

The final score combines the skill match percentage and TF-IDF similarity.

```text
Final Score =
0.70 × Skill Match + 0.30 × TF-IDF Similarity
```

The two components contribute as follows:

| Component         | Weight |
| ----------------- | -----: |
| Skill Match       |    70% |
| TF-IDF Similarity |    30% |

### 4. Expected Fit Score

When the job description is provided, the trained three-class Logistic Regression model predicts probabilities for the three fit categories.

The expected fit score is calculated as:

```text
Expected Fit Score =
100 × P(Good Fit) + 50 × P(Potential Fit)
```

The fit score is a relevance indicator, not a probability of getting hired.

When no job description is supplied, the application uses a role-profile heuristic instead of the trained model. This fallback score should not be interpreted as a model prediction.

---

## Machine Learning Model

HireLens uses a trained **Logistic Regression classification model** for resume-job fit prediction.

### Dataset

The model is trained using the public dataset:

`cnamuangtoun/resume-job-description-fit`

### Classification Categories

| Category      | Description                                            |
| ------------- | ------------------------------------------------------ |
| Good Fit      | Stronger predicted alignment with the job requirements |
| Potential Fit | Partial predicted alignment                            |
| No Fit        | Lower predicted alignment                              |

### Available Evaluation Results

The available project split reported:

| Evaluation Metric               | Result |
| ------------------------------- | -----: |
| Test Accuracy                   |  55.2% |
| Macro F1-score                  |  0.488 |
| Largest-class Baseline Accuracy |  48.7% |

**Important:** Most test resumes also occur in the training data. Therefore, these results do not provide a reliable estimate of performance on completely unseen applicants. Predictions are not probability-calibrated and should be treated as advisory.

The system should not be used as the sole basis for recruitment decisions. Human review and evaluation on representative, labeled data from the intended domain remain necessary.

---

## Project Structure

The main project components include:

```text
HireLens/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── train_resume_fit_model.py
│
├── utils/
│   ├── pdf_parser.py
│   ├── preprocess.py
│   ├── similarity.py
│   ├── resume_fit_model.py
│   ├── resume_fit_model.joblib
│   └── skills.py
│
└── resumes/
```

*The structure above describes the main application components. Refer to the repository for the complete current file structure.*

---

## Installation and Setup

Follow these steps to run HireLens locally.

### 1. Clone the Repository

```bash
git clone https://github.com/kashishbamania96-dev/HireLens.git
```

### 2. Navigate to the Project Directory

```bash
cd HireLens
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

---

## Retraining the Fit Model

The trained model artifact is stored at:

```text
utils/resume_fit_model.joblib
```

To retrain the model, place the labeled training CSV and optional test CSV in the project root:

```text
resume_job_train.csv
resume_job_test.csv
```

Run:

```bash
python train_resume_fit_model.py
```

The training CSV files are not required to run the application when the trained model artifact is available.

---

## Future Enhancements

Potential improvements include:

- Sentence Transformer embeddings for better semantic understanding.
- BERT-based semantic matching.
- Improved skill extraction and synonym recognition.
- Resume recommendation functionality.
- Automated interview question generation.
- LLM-based resume feedback.
- Automated resume improvement suggestions.
- Evaluation on larger and more representative datasets.

---

## Project Team

HireLens is developed collaboratively by the following M.Sc. Data Science students.

| Team Member          | SRN      | GitHub                                                           |
| -------------------- | -------- | ---------------------------------------------------------------- |
| **Kashish Bamania**  | R25DG004 | [@kashishbamania96-dev](https://github.com/kashishbamania96-dev) |
| **Mohammed Tanveer** | R25DG014 | [@tanveerkhazi27](https://github.com/tanveerkhazi27)             |

**Project Repository:**
[https://github.com/kashishbamania96-dev/HireLens](https://github.com/kashishbamania96-dev/HireLens)

Both team members are collaborators on the shared GitHub repository and contribute to the group project.

---

## Acknowledgement

We would like to express our sincere gratitude to our faculty guide, **Dr. Sneha N.**, for her guidance and support throughout the development of this project.

We also acknowledge the open-source Python libraries and publicly available dataset that supported the implementation of HireLens.

---

\<p align="center">
&#x20; \<strong>HireLens – Making Resume Screening More Structured and Efficient.\</strong>
\</p>

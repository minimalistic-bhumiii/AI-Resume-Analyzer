# AyuHI – AI Resume Analyzer

**Automated Resume Screening and Candidate Ranking Engine**

AyuHI is a Streamlit web application that helps both sides of the hiring process:

- **Job seekers** upload a resume and get an extracted profile, detected skills and practical suggestions to improve it.
- **Recruiters** build a candidate dataset, enter a job description, and get every candidate ranked by an overall suitability score, with analytics and a final screening report.

## Features

### For job seekers
- Sign in or create an account
- Upload a resume in PDF or DOCX format
- Automatic extraction of name, education, skills, experience, certifications and projects
- Rule-based suggestions to improve the resume (missing sections, thin content, no projects, and so on)

### For recruiters
- Recruiter sign in and account creation
- Two ways to add candidate data:
  - **AI Resume Processing:** upload several resumes and combine them into one dataset (`selected_resume_dataset.csv`, downloadable)
  - **Choose Your Files:** upload resumes (PDF, DOCX) or a CSV dataset directly
- Job description analysis that detects the required skills
- Candidate ranking table with matched skills, missing skills and suitability score
- Bar chart of the top 50 candidates
- Analytics: total candidates, average experience, top 20 candidates
- Final screening report

## How the app flows

**Job seeker:** Home → Login (Employee) → Sign in / Create account → Upload document → Resume analysis → AI resume improvement

**Recruiter:** Home → Login (Recruiter) → Sign in / Create account → Candidate data → Job description → Candidate ranking → Analytics → Final report

## How ranking works

Each candidate receives an **Overall Suitability Score** out of 100:

| Component  | Weight | How it is calculated                                               |
|------------|--------|--------------------------------------------------------------------|
| Skills     | 60%    | Percentage of the job's required skills the candidate has          |
| Experience | 25%    | Years of experience, capped at 5 years (5 or more years = 100%)    |
| Education  | 15%    | Level from 0 to 4 (diploma, bachelor, master, PhD) scaled to 100%  |

Candidates are sorted by this score, highest first.

## Project structure

```
ai-resume-analyzer/
├── ayuhi.py                  # App entry point (home, login, page routing)
├── .streamlit/
│   └── config.toml           # Theme settings
├── assets/
│   ├── logo.png
│   └── css/styles.css        # Custom styling
├── backend/
│   ├── account_manager.py    # Recruiter registration and sign in
│   ├── candidate_ranker.py   # Skill matching
│   ├── dataset_loader.py     # Turns CSV dataset rows into candidate records
│   ├── recommender.py        # Resume improvement suggestions
│   ├── resume_parser.py      # PDF/DOCX text and section extraction
│   └── text_processor.py     # Text cleaning, skill/education/experience extraction
├── frontend/
│   ├── components.py         # CSS loading and image helpers
│   ├── views_employee.py     # Job seeker pages
│   └── views_recruiter.py    # Recruiter pages
├── DATA/                     # Local data (not committed)
├── requirements.txt
└── README.md
```

## Setup (Windows, VS Code)

The app runs with the Anaconda Python at `C:\Users\bhumika\anaconda3\python.exe`.
All required packages (Streamlit, pandas, python-docx, pdfplumber) are already
installed there.

If you ever need to install or update them:

```
cd C:\Users\bhumika\Desktop\VS-CODE\ai-resume-analyzer
C:\Users\bhumika\anaconda3\python.exe -m pip install -r requirements.txt
```

> Note: the `.venv` folder in this project is blocked by Windows Application
> Control on this machine, so do not use it. The VS Code task, the batch file
> and `.vscode/settings.json` all point to Anaconda Python instead.

### Running it

Any of these work:

1. **VS Code (easiest):** press `Ctrl+Shift+B` and choose
   **Run AyuHI (Streamlit)**. The task uses Anaconda Python and sets the
   working folder automatically.
2. **VS Code terminal:** open a terminal in the project folder and run
   `C:\Users\bhumika\anaconda3\python.exe -m streamlit run ayuhi.py`
3. **Anaconda Prompt:** `cd` into the project folder and run
   `python -m streamlit run ayuhi.py`
4. **Windows Explorer:** double-click `run_app.bat`.

The app opens at http://localhost:8501.

Select the interpreter once with `Ctrl+Shift+P` → **Python: Select
Interpreter** → `C:\Users\bhumika\anaconda3\python.exe`. The interpreter path
is also preset in `.vscode/settings.json`.

Paths for the logo, CSS and `DATA/` are resolved from the project folder,
so the app works even if your terminal opens in a different directory.

## Candidate CSV format

When a CSV is uploaded under **Choose Your Files**, each row is treated as one candidate. The app is built for resume datasets such as `resume_data_for_ranking.csv` and reads these columns:

| Column                    | Used for                                                          |
|---------------------------|-------------------------------------------------------------------|
| `skills`                  | Skill matching (a list such as `['Python', 'SQL']` or plain text) |
| `degree_names`            | Education level (PhD, Master, Bachelor or Diploma)                |
| `start_dates`, `end_dates`| Total years of experience (`Current` and `Till Date` count as now)|
| `positions`               | Position shown next to the candidate                              |
| `candidate_name` (optional)| Candidate label; otherwise candidates are numbered by row        |

Columns that describe the job posting, such as `job_position_name` and `experiencere_requirement`, are not used for scoring.

## Data and privacy

Everything under `DATA/` (accounts, CSV datasets, uploaded resumes, saved datasets) is excluded from version control because it may contain personal information.

## Future improvements

- Extract required skills from the job description instead of relying on a fixed skills list
- Add text-similarity scoring (TF-IDF or embeddings) between resumes and the job description
- Store accounts in a database with hashed passwords
- Add automated tests for the extraction and ranking functions

## Tech stack

Python, Streamlit, pandas, python-docx, pdfplumber
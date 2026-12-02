"""Text cleaning and information extraction for resumes and job descriptions."""

import re

from .dataset_loader import (
    dataset_education_level,
    dataset_experience_years,
    parse_list_cell,
)


# ---------------------------------------------------------------------------
# Cleaning
# ---------------------------------------------------------------------------

def preprocess_text(text):
    """Lowercase and strip punctuation.

    Apostrophes are removed ("I'm" -> "im") and a dot is kept only between
    digits, so "2.5 years" survives while "B.Tech" becomes "b tech".
    """
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r"['\u2019]", "", text)
    text = re.sub(r"[^a-z0-9\s.]", " ", text)
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

# The original 14 skills come first so existing output order is unchanged.
SKILLS_LIST = [
    "python", "machine learning", "data analysis", "sql", "pandas",
    "numpy", "power bi", "nlp", "streamlit", "scikit-learn",
    "data visualization", "statistics", "excel", "tensorflow",
    # programming and web
    "java", "javascript", "typescript", "html", "css", "php", "ruby",
    "kotlin", "scala", "matlab", "sas", "react", "angular", "node js",
    "django", "flask", "fastapi", "spring boot", "rest api", "api",
    # data science and analytics
    "deep learning", "computer vision", "keras", "pytorch", "scipy",
    "matplotlib", "seaborn", "tableau", "data science", "data engineering",
    "big data", "hadoop", "spark", "hive", "etl", "data modeling",
    "feature engineering", "business intelligence", "data warehousing",
    # databases
    "mysql", "postgresql", "mongodb", "oracle", "sqlite", "nosql",
    # cloud and tools
    "aws", "azure", "gcp", "docker", "kubernetes", "git", "github",
    "linux", "jenkins", "devops", "terraform", "selenium", "jira",
    "agile", "scrum", "testing",
]

# Alternative spellings that count as the same skill.
SKILL_SYNONYMS = {
    "scikit-learn": ["sklearn"],
    "power bi": ["powerbi"],
    "nlp": ["natural language processing"],
    "postgresql": ["postgres"],
    "kubernetes": ["k8s"],
    "node js": ["nodejs"],
}


def _skill_pattern(phrase):
    cleaned = preprocess_text(phrase)
    # Letters on either side block a match ("sql" in "mysql", "excel" in
    # "excellent"); trailing digits are allowed ("python3").
    return re.compile(rf"(?<![a-z0-9]){re.escape(cleaned)}(?![a-z])")


_SKILL_PATTERNS = [
    (skill, [_skill_pattern(p) for p in [skill] + SKILL_SYNONYMS.get(skill, [])])
    for skill in SKILLS_LIST
]


def extract_skills(text):
    """Return the known skills mentioned in the text, in SKILLS_LIST order."""
    cleaned = preprocess_text(text)
    return [
        skill
        for skill, patterns in _SKILL_PATTERNS
        if any(pattern.search(cleaned) for pattern in patterns)
    ]


def parse_skills_from_csv(raw_skills):
    """Split a skills cell (list, "['A', 'B']" or "A, B; C") into a clean list."""
    if isinstance(raw_skills, (list, tuple, set)):
        return [str(s).strip() for s in raw_skills if str(s).strip()]
    return parse_list_cell(raw_skills)


# ---------------------------------------------------------------------------
# Experience
# ---------------------------------------------------------------------------

_YEARS = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b")
_MONTHS = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*months?\b")


def _tidy_number(value):
    value = round(float(value), 1)
    return int(value) if value == int(value) else value


def extract_experience_years(text):
    """Largest 'N years' (or 'N months') figure in the text; 0 if none."""
    cleaned = preprocess_text(text)
    years = [float(v) for v in _YEARS.findall(cleaned) if float(v) <= 50]
    if years:
        return _tidy_number(max(years))
    months = [float(v) for v in _MONTHS.findall(cleaned)]
    if months:
        return _tidy_number(max(months) / 12.0)
    return 0


def extract_experience_number(text):
    """First number found in the text (for cells such as '3 years'); 0 if none."""
    numbers = re.findall(r"\d+(?:\.\d+)?", str(text))
    return _tidy_number(numbers[0]) if numbers else 0


# ---------------------------------------------------------------------------
# Education
# ---------------------------------------------------------------------------

# (rank, label, pattern), highest level first. Two-letter degrees such as
# "M.E." or "B.A." need a dot or space between the letters, so "MS Office"
# is not mistaken for a master's degree.
_DEGREE_LEVELS = [
    (4, "PhD", re.compile(r"\bph\.?\s?d\b|\bdoctorate\b|\bdoctor of philosophy\b")),
    (3, "Master", re.compile(
        r"\bm(?:\.\s?|\s)?(?:sc|tech|com)\b"
        r"|\bm(?:\.\s?|\s)(?:e|a|s)\b"
        r"|\b(?:mca|mba|masters?|postgraduate|post graduate)\b"
    )),
    (2, "Bachelor", re.compile(
        r"\bb(?:\.\s?|\s)?(?:sc|tech|com)\b"
        r"|\bb(?:\.\s?|\s)(?:e|a|s)\b"
        r"|\b(?:bca|bba|bachelors?)\b"
    )),
    (1, "Diploma", re.compile(r"\b(?:diploma|associate degree)\b")),
]

_DEGREE_DISPLAY = {
    "bsc": "B.Sc", "btech": "B.Tech", "be": "B.E.", "ba": "B.A.", "bcom": "B.Com",
    "bca": "BCA", "bba": "BBA", "bs": "B.S.",
    "msc": "M.Sc", "mtech": "M.Tech", "me": "M.E.", "ma": "M.A.", "mcom": "M.Com",
    "mca": "MCA", "mba": "MBA", "ms": "M.S.",
}


def extract_education(text):
    """Highest degree found, e.g. 'Bachelor (B.Tech)', or 'Not Found'."""
    cleaned = preprocess_text(text).replace("scrum master", " ")
    for _, label, pattern in _DEGREE_LEVELS:
        match = pattern.search(cleaned)
        if match:
            token = re.sub(r"[^a-z]", "", match.group(0))
            display = _DEGREE_DISPLAY.get(token)
            return f"{label} ({display})" if display else label
    return "Not Found"


def education_to_number(text):
    """Education level: 4 PhD, 3 Master, 2 Bachelor, 1 Diploma, 0 unknown."""
    cleaned = preprocess_text(text)
    if re.search(r"\bdoctor", cleaned):
        return 4
    for rank, _, pattern in _DEGREE_LEVELS:
        if pattern.search(cleaned):
            return rank
    return 0


# ---------------------------------------------------------------------------
# Dataset helpers (kept for compatibility; see dataset_loader.py)
# ---------------------------------------------------------------------------

def parse_dataset_skills(text):
    return [skill.lower() for skill in parse_list_cell(text)]


def extract_dataset_education(text):
    level = dataset_education_level(text)
    return {"PhD": "phd", "Master": "master", "Bachelor": "bachelor",
            "Diploma": "diploma"}.get(level, "Not Found")


def extract_dataset_experience(start_dates, end_dates):
    return int(round(dataset_experience_years(start_dates, end_dates)))
"""Skill matching between a candidate and a job."""

import re

from .dataset_loader import parse_list_cell

# Spelling variants that should count as the same skill when comparing.
_SKILL_ALIASES = {
    "sklearn": "scikitlearn",
    "js": "javascript",
    "ml": "machinelearning",
    "k8s": "kubernetes",
    "postgres": "postgresql",
    "msexcel": "excel",
    "microsoftexcel": "excel",
    "naturallanguageprocessing": "nlp",
    "datavisualisation": "datavisualization",
}


def normalize_skill(skill):
    """Comparison key: 'Power BI', 'PowerBI' and 'power-bi' all become 'powerbi'."""
    key = re.sub(r"[^a-z0-9+#]", "", str(skill).lower())
    return _SKILL_ALIASES.get(key, key)


def _skill_map(skills):
    """Ordered {comparison key: display name}, without blanks or duplicates."""
    if isinstance(skills, str):
        skills = parse_list_cell(skills)
    mapping = {}
    for skill in skills or []:
        text = str(skill).strip()
        key = normalize_skill(text)
        if key and key not in mapping:
            mapping[key] = text
    return mapping


def calculate_skill_match(candidate_skills, job_skills):
    """Return (matched_skills, missing_skills, match_percentage).

    Both lists follow the job's skill order, so results are the same every run.
    """
    candidate = _skill_map(candidate_skills)
    job = _skill_map(job_skills)
    matched = [candidate[key] for key in job if key in candidate]
    missing = [job[key] for key in job if key not in candidate]
    percentage = (len(matched) / len(job)) * 100.0 if job else 0.0
    return matched, missing, percentage


def calculate_dataset_skill_match(candidate_skills, required_skills):
    """Percentage of required skills the candidate has (whole-skill matching)."""
    return calculate_skill_match(candidate_skills, required_skills)[2]
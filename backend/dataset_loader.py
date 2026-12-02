"""Helpers for turning one row of a resume dataset CSV into a candidate record.

Built for files like resume_data_for_ranking.csv, where each row holds a
candidate's own data in columns such as:
    skills, degree_names, start_dates, end_dates, positions
Columns that describe the *job* (job_position_name, experiencere_requirement,
educationaL_requirements, skills_required) are deliberately not used for
candidate experience or education.
"""

import ast
import re
from datetime import datetime

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
_PRESENT_WORDS = ("current", "present", "ongoing", "till date", "till now", "to date", "now")


def parse_list_cell(value):
    """Turn a cell like "['A', 'B']" (or plain 'A, B') into a list of strings."""
    if value is None:
        return []
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return []
    if text.startswith("["):
        try:
            parsed = ast.literal_eval(text)
            if isinstance(parsed, (list, tuple)):
                return [str(item).strip() for item in parsed if item is not None]
        except (ValueError, SyntaxError):
            pass
    return [part.strip() for part in re.split(r"[,;|]", text.strip("[]")) if part.strip()]


def _to_month_index(text, now):
    """'Nov 2019' -> a month count; 'Current' / 'Till Date' -> now; unknown -> None."""
    low = str(text).strip().lower()
    if any(word in low for word in _PRESENT_WORDS):
        return now.year * 12 + now.month
    year = re.search(r"\b(19\d{2}|20\d{2})\b", low)
    if not year:
        return None
    month = next((number for key, number in _MONTHS.items() if key in low), 1)
    return int(year.group(1)) * 12 + month


def dataset_experience_years(start_dates, end_dates, now=None):
    """Total years of work experience from parallel start/end date lists."""
    now = now or datetime.now()
    starts = parse_list_cell(start_dates)
    ends = parse_list_cell(end_dates)
    total_months = 0
    for start, end in zip(starts, ends):
        start_index = _to_month_index(start, now)
        end_index = _to_month_index(end, now)
        if start_index is not None and end_index is not None and end_index >= start_index:
            total_months += end_index - start_index
    return round(total_months / 12.0, 1)


def dataset_education_level(degree_names):
    """Highest level found in the degrees: PhD > Master > Bachelor > Diploma."""
    text = " ".join(parse_list_cell(degree_names)).lower()
    if not text:
        return "Not Specified"
    if re.search(r"ph\.?\s?d|doctor", text):
        return "PhD"
    if re.search(
        r"\bm\.?\s?(sc|tech|e|s|a|com|ca|b\.?a)\b|\bmca\b|\bmba\b|master|\bmsc\b|\bmtech\b",
        text,
    ):
        return "Master"
    if re.search(
        r"\bb\.?\s?(sc|tech|e|s|a|com|ca)\b|\bbca\b|\bbba\b|\bbsc\b|\bbtech\b|bachelor|honou?rs",
        text,
    ):
        return "Bachelor"
    if re.search(r"diploma|associate|certificate", text):
        return "Diploma"
    return "Not Specified"


def _first_value(row, names):
    """First non-empty value among the given column names (case-insensitive)."""
    lookup = {str(column).strip().lower(): column for column in row.index}
    for name in names:
        column = lookup.get(name.lower())
        if column is None:
            continue
        value = row[column]
        text = str(value).strip()
        if text and text.lower() != "nan":
            return value
    return None


def build_candidate_from_dataset_row(row, number):
    """Convert one CSV row (a pandas Series) into the dict the ranking page expects."""
    positions = parse_list_cell(_first_value(row, ["positions", "job_position", "position"]))
    position = positions[0] if positions else ""

    name = _first_value(row, ["candidate_name", "name", "candidate"])
    if name is not None:
        candidate_label = str(name).strip()
    elif position:
        candidate_label = f"Candidate #{number} ({position})"
    else:
        candidate_label = f"Candidate #{number}"

    skills = ", ".join(parse_list_cell(_first_value(row, ["skills"])))

    degrees = _first_value(row, ["degree_names", "degree"])
    major_raw = _first_value(row, ["major_field_of_studies", "major"])
    major = ", ".join(parse_list_cell(major_raw)) if major_raw is not None else ""
    if degrees is not None:
        level = dataset_education_level(degrees)
        education = f"{level} in {str(major).strip()}" if major and level != "Not Specified" else level
    elif major:
        education = str(major).strip()
    else:
        education = "Not Specified"

    starts = _first_value(row, ["start_dates"])
    if starts is not None:
        experience = dataset_experience_years(starts, _first_value(row, ["end_dates"]))
    else:
        plain = _first_value(row, [
            "experience (years)", "experience_years", "experience",
        ])
        digits = re.findall(r"\d+(?:\.\d+)?", str(plain)) if plain is not None else []
        experience = float(digits[0]) if digits else 0.0

    return {
        "Candidate": candidate_label,
        "Experience (Years)": experience,
        "Education": education,
        "Skills": skills,
        "Resume Text": f"Position: {position}\nEducation: {education}\nSkills: {skills}",
    }
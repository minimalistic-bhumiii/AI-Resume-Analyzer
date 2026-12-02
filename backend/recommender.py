"""Rule-based resume improvement suggestions."""

import re

_EMAIL_HINT = re.compile(r"@|\be ?mail\b|\bgmail\b|\byahoo\b|\boutlook\b|\bhotmail\b")


def _has_items(value):
    if isinstance(value, str):
        return bool(value.strip()) and value.strip().lower() != "not found"
    return bool(value)


def _to_number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def generate_resume_suggestions(resume_text, skills, education, experience, email=None):
    """Return a list of suggestions for improving the resume.

    resume_text may be raw or cleaned. Pass the email found in the resume, if
    any, as `email`: cleaned text loses the "@" sign, so it cannot be reliable.
    """
    text = (resume_text or "").lower()
    suggestions = []

    if not text.strip():
        suggestions.append(
            "Upload a resume with readable text so that more information can be analyzed."
        )

    if not _has_items(skills):
        suggestions.append(
            "Add a clear Technical Skills section containing the technologies and tools you know."
        )
    if not _has_items(education):
        suggestions.append(
            "Add your educational qualification clearly, including your degree and field of study."
        )
    if _to_number(experience) == 0:
        suggestions.append(
            "If you have internships, projects, training or work experience, describe them "
            "clearly with your role and responsibilities."
        )

    if text.strip():
        if len(text.split()) < 100:
            suggestions.append(
                "Your resume looks short. Add more detail about your skills, projects and achievements."
            )
        if not re.search(r"\b(summary|objective|profile)\b", text):
            suggestions.append(
                "Consider adding a short professional summary that introduces your background, "
                "skills and career interests."
            )
        if not re.search(r"\bprojects?\b", text):
            suggestions.append(
                "Add a Projects section to highlight practical work, technologies used and your contribution."
            )
        if not re.search(r"\b(certifications?|certificates?)\b", text):
            suggestions.append(
                "Add relevant certifications or courses to show that you keep learning."
            )
        if not email and not _EMAIL_HINT.search(text):
            suggestions.append(
                "Make sure your professional contact information, such as an email address, is clearly visible."
            )

    if not suggestions:
        suggestions.append(
            "Your resume contains the main information expected in a basic resume. Consider "
            "improving the wording and presentation of your strongest skills and achievements."
        )
    return suggestions
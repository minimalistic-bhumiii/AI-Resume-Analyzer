"""Reading resume files (DOCX, PDF, CSV) and pulling a profile out of a DOCX."""

import os
import re

import streamlit as st
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def _rewind(file_like):
    """Go back to the start of an uploaded file so it can be read again."""
    if hasattr(file_like, "seek"):
        file_like.seek(0)


def _docx_lines(document):
    """Text lines of a DOCX in reading order: header, paragraphs and tables."""
    seen_headers = set()
    for section in document.sections:
        for paragraph in section.header.paragraphs:
            text = paragraph.text.strip()
            if text and text not in seen_headers:
                seen_headers.add(text)
                yield text

    for child in document.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            yield Paragraph(child, document).text
        elif tag == "tbl":
            table = Table(child, document)
            for row in table.rows:
                seen_cells = set()
                for cell in row.cells:
                    if cell._tc in seen_cells:  # merged cells repeat
                        continue
                    seen_cells.add(cell._tc)
                    for paragraph in cell.paragraphs:
                        yield paragraph.text


# ---------------------------------------------------------------------------
# Section headings
# ---------------------------------------------------------------------------

_SECTION_HEADINGS = {
    "education": {
        "education", "educational qualification", "educational qualifications",
        "academic qualification", "academic qualifications", "academics",
        "qualification", "qualifications", "education and training",
    },
    "skills": {
        "skills", "skill", "technical skills", "key skills", "core skills",
        "skills and tools", "technical skills and tools", "tools and technologies",
        "technologies", "core competencies", "skill set", "skillset",
    },
    "certifications": {
        "certifications", "certification", "certificates", "certificate",
        "licenses and certifications", "courses and certifications",
        "certifications and courses",
    },
    "projects": {
        "projects", "project", "academic projects", "personal projects",
        "key projects", "project work", "projects and internships",
    },
    # Headings that end the current section without being captured.
    "other": {
        "experience", "work experience", "professional experience",
        "employment history", "internship", "internships", "objective",
        "career objective", "summary", "professional summary", "profile",
        "about me", "declaration", "personal details", "references",
        "hobbies", "interests", "languages", "achievements",
    },
}

# Used only for lines that end with a colon, e.g. "Education Details:".
_HEADING_KEYWORDS = {
    "education": ("education", "academic", "qualification"),
    "skills": ("skill", "technolog", "tools"),
    "certifications": ("certif", "license"),
    "projects": ("project",),
    "other": ("experience", "objective", "summary", "profile", "internship"),
}

_NOT_A_NAME = {"resume", "curriculum vitae", "cv", "biodata", "bio data",
               "contact", "contact details"}
for _names in _SECTION_HEADINGS.values():
    _NOT_A_NAME |= _names

_BULLET = re.compile(r"^[\u2022\u25cf\u25aa\u25e6\u2023\-\u2013\u2014*]+\s*")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_NAME_SHAPE = re.compile(r"[A-Za-z][A-Za-z.'\-]*(?: [A-Za-z][A-Za-z.'\-]*){0,3}")


def _heading_key(text):
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _match_heading(line):
    """Return (section, text after the colon) if the line is a heading, else None."""
    head, colon, rest = line.partition(":")
    key = _heading_key(head if colon else line)
    for section, names in _SECTION_HEADINGS.items():
        if key in names:
            return section, rest.strip()
    words = key.split()
    if colon and not rest.strip() and 1 <= len(words) <= 4:
        for section, keywords in _HEADING_KEYWORDS.items():
            if any(word.startswith(k) for word in words for k in keywords):
                return section, ""
    return None


def _guess_name(lines, file_name):
    """First of the opening lines that looks like a person's name."""
    for line in lines[:6]:
        candidate = re.sub(r"\s+", " ", line).strip()
        if not candidate or "@" in candidate or re.search(r"\d", candidate):
            continue
        if _heading_key(candidate) in _NOT_A_NAME:
            continue
        if _NAME_SHAPE.fullmatch(candidate):
            return candidate.title() if candidate.isupper() else candidate
    if file_name:
        return os.path.splitext(file_name)[0].replace("_", " ").replace("-", " ").title()
    return ""


# ---------------------------------------------------------------------------
# DOCX profile
# ---------------------------------------------------------------------------

def extract_docx_profile(file_file_like_or_path, file_name=""):
    """Parse a DOCX resume into a dict. Does not touch Streamlit."""
    if not isinstance(file_file_like_or_path, (str, os.PathLike)):
        _rewind(file_file_like_or_path)
    document = Document(file_file_like_or_path)

    lines = []
    for raw in _docx_lines(document):
        text = _BULLET.sub("", raw.strip()).strip()
        if text:
            lines.append(text)

    sections = {"education": [], "skills": [], "certifications": [], "projects": []}
    current = None
    for line in lines:
        heading = _match_heading(line)
        if heading:
            section, inline = heading
            current = None if section == "other" else section
            if current and inline:
                sections[current].append(inline)
            continue
        if current:
            sections[current].append(line)

    emails = _EMAIL.findall("\n".join(lines))
    return {
        "name": _guess_name(lines, file_name),
        "email": emails[0] if emails else "",
        "education": "\n".join(sections["education"]),
        "skills": ", ".join(sections["skills"]),
        "certifications": "\n".join(sections["certifications"]),
        "projects": "\n".join(sections["projects"]),
        "lines": lines,
    }


def parse_docx(file_file_like_or_path, file_name=""):
    """Parse a DOCX resume and store the results in st.session_state."""
    profile = extract_docx_profile(file_file_like_or_path, file_name)

    # Clear values from a previously uploaded resume so they cannot linger.
    for key in ("employee_education", "employee_skills", "employee_certifications",
                "employee_projects", "employee_email"):
        st.session_state.pop(key, None)

    if profile["name"]:
        st.session_state["candidate_name"] = profile["name"]
        st.session_state["employee_name"] = profile["name"]
    if profile["email"]:
        st.session_state["employee_email"] = profile["email"]
        st.session_state["user_email"] = profile["email"]
    if profile["education"]:
        st.session_state["employee_education"] = profile["education"]
    if profile["skills"]:
        st.session_state["employee_skills"] = profile["skills"]
    if profile["certifications"]:
        st.session_state["employee_certifications"] = profile["certifications"]
    if profile["projects"]:
        st.session_state["employee_projects"] = profile["projects"]
    return profile


# ---------------------------------------------------------------------------
# Plain text extraction
# ---------------------------------------------------------------------------

def extract_text_from_resume(uploaded_file):
    """Return the text of an uploaded PDF, DOCX or CSV (empty string if unreadable)."""
    file_name = getattr(uploaded_file, "name", "").lower()
    _rewind(uploaded_file)

    if file_name.endswith(".pdf"):
        import pdfplumber

        text = ""
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text

    if file_name.endswith(".docx"):
        document = Document(uploaded_file)
        return "\n".join(line for line in _docx_lines(document)) + "\n"

    if file_name.endswith(".csv"):
        try:
            import pandas as pd

            df = pd.read_csv(uploaded_file)
            return df.astype(str).apply(lambda row: " ".join(row), axis=1).str.cat(sep="\n")
        except Exception:
            return ""

    return ""
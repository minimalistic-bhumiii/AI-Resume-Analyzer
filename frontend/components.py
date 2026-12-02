import base64
from pathlib import Path

import streamlit as st

# Always resolve assets from the project folder, not from VS Code's
# current working directory. The app then works however it is launched.
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def resolve_project_file(file_path):
    """Return an existing path inside the project for a relative file name."""
    path = Path(file_path)
    if not path.is_absolute():
        candidate = PROJECT_ROOT / path
        # Older screens pass just "logo.png"; the real file is in assets/.
        if not candidate.exists() and path.parent == Path("."):
            candidate = PROJECT_ROOT / "assets" / path
        path = candidate
    return path


def load_css(file_path="assets/css/styles.css"):
    """Loads custom CSS file into Streamlit."""
    path = resolve_project_file(file_path)
    if path.is_file():
        st.markdown(
            f"<style>{path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def get_image_as_base64(file_path):
    """Converts a local image file to a base64 string for HTML embedding."""
    path = resolve_project_file(file_path)
    if path.is_file():
        return base64.b64encode(path.read_bytes()).decode("utf-8")
    return ""

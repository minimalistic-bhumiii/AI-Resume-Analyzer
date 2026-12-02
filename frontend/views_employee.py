import os
import streamlit as st

from frontend.components import get_image_as_base64
from backend.recommender import generate_resume_suggestions
from backend.resume_parser import extract_text_from_resume, parse_docx
from backend.text_processor import (
    extract_education,
    extract_experience_years,
    extract_skills,
    preprocess_text,
)


def render_employee_view(page):
    """Render employee (job seeker) pages from the original application."""

    # =========================================================
    # EMPLOYEE AUTHENTICATION
    # =========================================================

    if page == "Employee Authentication":

        employee_logo_base64 = get_image_as_base64("assets/logo.png")

        st.markdown(
            f"""
            <div class="page-hero">
                <img src="data:image/png;base64,{employee_logo_base64}"
                     style="
                         width:145px;
                         height:145px;
                         object-fit:contain;
                         display:block;
                         margin:0 auto;
                     ">
                <div style="
                    color:#cbd5e1;
                    font-size:18px;
                    font-weight:600;
                    margin-top:-8px;
                    margin-bottom:12px;
                ">
                    AI Resume Analyzer
                </div>
                <div style="
                    color:white;
                    font-size:34px;
                    font-weight:800;
                ">
                    User Authentication
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                text-align:center;
                color:#64748b;
                font-size:17px;
                font-weight:500;
                margin-bottom:20px;
            ">
                Choose an option to continue
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_l, col_m, col_r = st.columns([3, 2, 3])

        with col_m:
            if st.button(
                "Sign In",
                key="emp_auth_signin",
                use_container_width=True,
                type="primary",
            ):
                st.session_state["page"] = "Employee Sign In"
                st.rerun()

            if st.button(
                "Create Account",
                key="emp_auth_create",
                use_container_width=True,
                type="primary",
            ):
                st.session_state["page"] = "Employee Create Account"
                st.rerun()

        return True

    # =========================================================
    # EMPLOYEE SIGN IN
    # =========================================================

    elif page == "Employee Sign In":

        employee_logo_base64 = get_image_as_base64("assets/logo.png")

        st.markdown(
            f"""
            <div class="page-hero">
                <img src="data:image/png;base64,{employee_logo_base64}"
                    style="
                        width:145px;
                        height:145px;
                        object-fit:contain;
                        display:block;
                        margin:0 auto;
                    ">
                <div style="
                    color:#cbd5e1;
                    font-size:18px;
                    font-weight:600;
                    margin-top:-8px;
                    margin-bottom:12px;
                ">
                    AI Resume Analyzer
                </div>
                <div style="
                    color:white;
                    font-size:34px;
                    font-weight:800;
                ">
                    User Authentication
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                text-align:center;
                color:#64748b;
                font-size:26px;
                font-weight:700;
                margin-bottom:25px;
            ">
                Sign In
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_l, col_m, col_r = st.columns([1, 3, 1])

        with col_m:
            default_email = st.session_state.get("user_email", "")
            candidate_email = st.text_input(
                "Candidate Email",
                value=default_email,
                placeholder="Enter candidate email",
            )
            candidate_password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
            )

            st.write("")
            btn_l, btn_m, btn_r = st.columns([1, 1, 1])
            with btn_m:
                if st.button(
                    "Sign In",
                    key="emp_login_btn",
                    use_container_width=True,
                    type="primary",
                ):
                    if candidate_email and candidate_password:
                        st.session_state["user_role"] = "Employee"
                        st.session_state["user_email"] = candidate_email
                        st.session_state["page"] = "Upload Your Document"
                        st.rerun()
                    else:
                        st.error("Please enter both email and password.")

        return True

    # =========================================================
    # EMPLOYEE CREATE ACCOUNT
    # =========================================================

    elif page == "Employee Create Account":

        employee_logo_base64 = get_image_as_base64("assets/logo.png")

        st.markdown(
            f"""
            <div class="page-hero">
                <img src="data:image/png;base64,{employee_logo_base64}"
                    style="
                        width:145px;
                        height:145px;
                        object-fit:contain;
                        display:block;
                        margin:0 auto;
                    ">
                <div style="
                    color:#cbd5e1;
                    font-size:18px;
                    font-weight:600;
                    margin-top:-8px;
                    margin-bottom:12px;
                ">
                    AI Resume Analyzer
                </div>
                <div style="
                    color:white;
                    font-size:34px;
                    font-weight:800;
                ">
                    User Authentication
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                text-align:center;
                color:#64748b;
                font-size:26px;
                font-weight:700;
                margin-bottom:25px;
            ">
                Create Account
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_l, col_m, col_r = st.columns([1, 3, 1])

        with col_m:
            candidate_name = st.text_input(
                "Candidate Name", placeholder="Enter candidate name"
            )
            candidate_email = st.text_input(
                "Candidate Email", placeholder="Enter candidate email"
            )
            password = st.text_input(
                "Password", type="password", placeholder="Create a password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password",
            )

            st.write("")
            btn_l, btn_m, btn_r = st.columns([1, 1, 1])
            with btn_m:
                if st.button(
                    "Create Account",
                    key="emp_reg_btn",
                    use_container_width=True,
                    type="primary",
                ):
                    if not candidate_name or not candidate_email or not password:
                        st.error("Please fill in all required fields.")
                    elif password != confirm_password:
                        st.error("Passwords do not match!")
                    else:
                        st.session_state["candidate_name"] = candidate_name
                        st.session_state["user_email"] = candidate_email
                        st.session_state["candidate_password"] = password
                        st.success(
                            "Account created successfully! Redirecting to Sign In..."
                        )
                        st.session_state["page"] = "Employee Sign In"
                        st.rerun()

        return True

    # =========================================================
    # UPLOAD YOUR DOCUMENT
    # =========================================================

    elif page == "Upload Your Document":

        upload_logo_base64 = get_image_as_base64("assets/logo.png")

        st.markdown(
            f"""
            <div class="page-hero">
                <img src="data:image/png;base64,{upload_logo_base64}"
                    style="
                        width:145px;
                        height:145px;
                        object-fit:contain;
                        display:block;
                        margin:0 auto;
                    ">
                <div style="
                    color:#cbd5e1;
                    font-size:18px;
                    font-weight:600;
                    margin-top:-8px;
                    margin-bottom:12px;
                ">
                    AI Resume Analyzer
                </div>
                <div style="
                    color:white;
                    font-size:38px;
                    font-weight:800;
                    margin-bottom:12px;
                ">
                    Upload Your Document
                </div>
                <div style="
                    color:#cbd5e1;
                    font-size:17px;
                    font-weight:600;
                    max-width:850px;
                    margin:auto;
                    line-height:1.6;
                ">
                    Upload your resume and let AI analyze it to identify areas
                    for improvement and help make it more effective.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                color:#123b7a;
                font-size:24px;
                font-weight:700;
                margin-bottom:15px;
            ">
                Select Document
            </div>
            """,
            unsafe_allow_html=True,
        )

        uploaded_resume = st.file_uploader(
            "Choose your resume",
            type=["pdf", "docx"],
            key="employee_resume_upload",
        )

        if uploaded_resume:
            file_name = uploaded_resume.name
            st.session_state["employee_resume_file_name"] = file_name

            st.write("")
            col_l, col_m, col_r = st.columns([3, 2, 3])
            with col_m:
                if st.button(
                    "Submit",
                    use_container_width=True,
                    type="primary",
                    key="employee_resume_submit",
                ):
                    try:
                        docx_profile = {}
                        if file_name.lower().endswith(".docx"):
                            docx_profile = parse_docx(
                                uploaded_resume, file_name=file_name
                            )

                        extracted_text = extract_text_from_resume(uploaded_resume)
                        if not extracted_text.strip():
                            st.error(
                                "We could not extract readable text from this resume."
                            )
                        else:
                            cleaned_text = preprocess_text(extracted_text)
                            detected_skills = extract_skills(cleaned_text)
                            detected_education = extract_education(cleaned_text)

                            if not detected_skills and docx_profile.get("skills"):
                                detected_skills = [
                                    s.strip()
                                    for s in docx_profile["skills"].split(",")
                                    if s.strip()
                                ]

                            if (
                                detected_education == "Not Found"
                                and docx_profile.get("education")
                            ):
                                detected_education = docx_profile["education"]

                            st.session_state["employee_resume_text"] = extracted_text
                            st.session_state["employee_cleaned_text"] = cleaned_text
                            st.session_state["employee_skills"] = detected_skills
                            st.session_state["employee_experience"] = (
                                extract_experience_years(cleaned_text)
                            )
                            st.session_state["employee_education"] = detected_education
                            st.session_state["resume_processed"] = True
                    except Exception as e:
                        st.error(f"Unable to process the resume: {e}")

        if st.session_state.get("resume_processed"):
            col_s1, col_s2, col_s3 = st.columns([3, 2, 3])
            with col_s2:
                st.markdown(
                    """
                    <div style="
                        background-color: #d1fae5;
                        color: #065f46;
                        border: 1px solid #a7f3d0;
                        border-radius: 20px;
                        padding: 8px 16px;
                        text-align: center;
                        font-weight: 600;
                        font-size: 14px;
                        margin: 10px auto;
                        width: 100%;
                    ">
                        Your resume successfully processed!
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            st.write("")
            col_l, col_m, col_r = st.columns([3, 2, 3])
            with col_m:
                if st.button(
                    "Next: Resume Analysis →",
                    use_container_width=True,
                    type="primary",
                    key="next_resume_analysis",
                ):
                    st.session_state["page"] = "Resume Analysis"
                    st.rerun()

        return True

    # =========================================================
    # RESUME ANALYSIS
    # =========================================================

    elif page == "Resume Analysis":

        analysis_logo_base64 = get_image_as_base64("assets/logo.png")

        st.markdown(
            f"""
            <div class="page-hero">
                <img src="data:image/png;base64,{analysis_logo_base64}"
                    style="
                        width:145px;
                        height:145px;
                        object-fit:contain;
                        display:block;
                        margin:0 auto;
                    ">
                <div style="
                    color:#cbd5e1;
                    font-size:18px;
                    font-weight:600;
                    margin-top:-8px;
                    margin-bottom:12px;
                ">
                    AI Resume Analyzer
                </div>
                <div style="
                    color:white;
                    font-size:38px;
                    font-weight:800;
                    margin-bottom:12px;
                ">
                    Resume Analysis
                </div>
                <div style="
                    color:#cbd5e1;
                    font-size:17px;
                    font-weight:600;
                    max-width:850px;
                    margin:auto;
                    line-height:1.6;
                ">
                    Review the information extracted from your resume
                    and understand how your profile is presented.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                color:#123b7a;
                font-size:25px;
                font-weight:800;
                margin-bottom:25px;
            ">
                Here's What We Found in Your Resume
            </div>
            """,
            unsafe_allow_html=True,
        )

        file_name = st.session_state.get("employee_resume_file_name", "Resume")
        fallback_name = (
            os.path.splitext(file_name)[0].replace("_", " ").replace("-", " ").title()
            if file_name
            else "Not Found"
        )
        candidate_name = (
            st.session_state.get("candidate_name")
            or st.session_state.get("employee_name")
            or fallback_name
        )
        education = st.session_state.get("employee_education", "Not Found")
        experience = st.session_state.get("employee_experience", 0)
        skills = st.session_state.get("employee_skills", [])
        certifications = st.session_state.get("employee_certifications", "Not Found")
        projects = st.session_state.get("employee_projects", "Not Found")

        formatted_skills = (
            ", ".join(skills) if isinstance(skills, list) else str(skills)
        )
        formatted_certs = (
            ", ".join(certifications)
            if isinstance(certifications, list)
            else str(certifications)
        )
        formatted_projects = (
            ", ".join(projects) if isinstance(projects, list) else str(projects)
        )

        html_content = f"""<div style="line-height: 2.2; color: #1e293b; font-size: 21px; margin-bottom: 25px;">
<div><b>Candidate Name:</b> {candidate_name}</div>
<div><b>Education:</b> {education}</div>
<div><b>Skills:</b> {formatted_skills}</div>
<div><b>Experience:</b> {experience} years</div>
<div><b>Certifications:</b> {formatted_certs}</div>
<div><b>Projects:</b> {formatted_projects}</div>
<div><b>Document:</b> {file_name}</div>
</div>"""
        st.markdown(html_content, unsafe_allow_html=True)

        st.write("")
        col_l, col_m, col_r = st.columns([3, 2, 3])
        with col_m:
            if st.button(
                "Next: AI Resume Improvement →",
                use_container_width=True,
                type="primary",
                key="next_resume_improvement",
            ):
                st.session_state["page"] = "AI Resume Improvement"
                st.rerun()

        return True

    # =========================================================
    # AI RESUME IMPROVEMENT
    # =========================================================

    elif page == "AI Resume Improvement":

        improvement_logo_base64 = get_image_as_base64("assets/logo.png")

        st.markdown(
            f"""
            <div class="page-hero">
                <img src="data:image/png;base64,{improvement_logo_base64}"
                    style="
                        width:145px;
                        height:145px;
                        object-fit:contain;
                        display:block;
                        margin:0 auto;
                    ">
                <div style="
                    color:#cbd5e1;
                    font-size:18px;
                    font-weight:600;
                    margin-top:-8px;
                    margin-bottom:12px;
                ">
                    AI Resume Analyzer
                </div>
                <div style="
                    color:white;
                    font-size:38px;
                    font-weight:800;
                    margin-bottom:12px;
                ">
                    AI Resume Improvement
                </div>
                <div style="
                    color:#cbd5e1;
                    font-size:17px;
                    font-weight:600;
                    max-width:850px;
                    margin:auto;
                    line-height:1.6;
                ">
                    Get practical suggestions to make your resume clearer,
                    stronger, and more effective.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                background:#eaf6ff;
                border-radius:20px;
                padding:28px;
                text-align:center;
                margin-bottom:25px;
            ">
                <div style="
                    font-size:42px;
                    margin-bottom:10px;
                ">
                    🤖
                </div>
                <div style="
                    color:#64748b;
                    font-size:16px;
                    line-height:1.6;
                    max-width:750px;
                    margin:auto;
                ">
                   AyuHI bot is checking your resume content, structure,
                    skills and profile information to identify areas
                    that can be improved.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        resume_text = st.session_state.get(
            "employee_resume_text",
            st.session_state.get("employee_cleaned_text", ""),
        )
        skills = st.session_state.get("employee_skills", [])
        education = st.session_state.get("employee_education", "Not Found")
        experience = st.session_state.get("employee_experience", 0)
        email = st.session_state.get("employee_email")

        suggestions = generate_resume_suggestions(
            resume_text=resume_text,
            skills=skills,
            education=education,
            experience=experience,
            email=email,
        )

        st.markdown(
            """
            <div style="
                color:#123b7a;
                font-size:25px;
                font-weight:800;
                margin:25px 0 18px 0;
            ">
                💡 Suggestions for Improvement
            </div>
            """,
            unsafe_allow_html=True,
        )

        for index, suggestion in enumerate(suggestions, start=1):
            st.markdown(
                f"""
                <div style="
                    background:white;
                    border:1px solid #dbeafe;
                    border-radius:16px;
                    padding:20px;
                    margin-bottom:12px;
                    box-shadow:0 4px 14px rgba(30,64,175,0.05);
                ">
                    <span style="
                        color:#2563eb;
                        font-weight:800;
                        font-size:18px;
                    ">
                        {index}.
                    </span>
                    <span style="
                        color:#334155;
                        font-size:16px;
                        line-height:1.6;
                        margin-left:8px;
                    ">
                        {suggestion}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.session_state["employee_suggestions"] = suggestions
        st.write("")
        col_l, col_m, col_r = st.columns([2, 1, 2])
        with col_m:
            if st.button(
                "Back to Home",
                use_container_width=True,
                type="primary",
                key="back_to_home_btn",
            ):
                st.session_state["page"] = "Upload Your Document"
                st.rerun()

        return True

    return False
import pandas as pd
import streamlit as st

from frontend.components import PROJECT_ROOT, get_image_as_base64

from backend.account_manager import (
    authenticate_recruiter,
    register_recruiter,
)
from backend.dataset_loader import build_candidate_from_dataset_row
from backend.resume_parser import extract_text_from_resume

from backend.text_processor import (
    preprocess_text,
    extract_skills,
    extract_experience_years,
    extract_education,
    extract_experience_number,
    education_to_number,
    parse_skills_from_csv,
)

from backend.candidate_ranker import calculate_skill_match


def _render_html(html_str):
    """Strip blank lines and indentation so Markdown never turns HTML into a code block."""
    cleaned = "\n".join(
        line.strip() for line in html_str.splitlines() if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def render_recruiter_view(page, navigate_to=None):
    """Render recruiter-side pages from the original application."""

    if navigate_to is None:

        def navigate_to(page_name):
            st.session_state["page"] = page_name
            st.rerun()

    # =========================================================
    # RECRUITER AUTHENTICATION
    # =========================================================

    if page == "Recruiter Authentication":

        recruiter_logo_base64 = get_image_as_base64("assets/logo.png")

        _render_html(
            f"""
            <div class="recruiter-auth-hero">
                <img src="data:image/png;base64,{recruiter_logo_base64}" class="recruiter-auth-logo">
                <div class="recruiter-auth-ai-title">AI Resume Analyzer</div>
                <div class="recruiter-auth-title">Recruiter Authentication</div>
            </div>
            """
        )

        _render_html(
            """
            <div class="auth-option-text">
                Choose an option to continue
            </div>
            """
        )

        col_left, col_center, col_right = st.columns([2, 1, 2])

        with col_center:

            if st.button("Sign In", use_container_width=True):
                st.session_state["page"] = "Recruiter Sign In"
                st.rerun()

            if st.button("Create Account", use_container_width=True):
                st.session_state["page"] = "Recruiter Create Account"
                st.rerun()

        return True

    # =========================================================
    # RECRUITER CREATE ACCOUNT
    # =========================================================

    elif page == "Recruiter Create Account":

        recruiter_logo_base64 = get_image_as_base64("assets/logo.png")

        _render_html(
            f"""
            <div class="create-recruiter-hero">
                <img src="data:image/png;base64,{recruiter_logo_base64}" class="create-recruiter-logo">
                <div class="create-recruiter-ai-title">AI Resume Analyzer</div>
                <div class="create-recruiter-title">Recruiter Authentication</div>
            </div>
            """
        )

        _render_html(
            """
            <div class="create-account-heading">
                Create Account
            </div>
            """
        )

        company_name = st.text_input(
            "Company Name",
            placeholder="Enter company name",
        )

        company_email = st.text_input(
            "Company Email",
            placeholder="Enter company email",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Create a password",
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter your password",
        )

        col_left, col_center, col_right = st.columns([2, 1, 2])

        with col_center:

            if st.button(
                "Create Account",
                use_container_width=True,
            ):

                if password != confirm_password:

                    st.warning("Passwords do not match.")

                else:

                    created, message = register_recruiter(
                        company_name,
                        company_email,
                        password,
                    )

                    if created:

                        st.session_state["user_role"] = "Recruiter"
                        st.session_state["company_name"] = company_name.strip()
                        st.session_state["company_email"] = company_email.strip()
                        st.session_state["page"] = "Recruiter Sign In"

                        st.success(
                            "Account created successfully! Please sign in."
                        )

                        st.rerun()

                    else:

                        st.error(message)

        return True

    # =========================================================
    # RECRUITER SIGN IN
    # =========================================================

    elif page == "Recruiter Sign In":

        recruiter_logo_base64 = get_image_as_base64("assets/logo.png")

        _render_html(
            f"""
            <div class="signin-recruiter-hero">
                <img src="data:image/png;base64,{recruiter_logo_base64}" class="signin-recruiter-logo">
                <div class="signin-recruiter-ai-title">AI Resume Analyzer</div>
                <div class="signin-recruiter-title">Recruiter Authentication</div>
            </div>
            """
        )

        _render_html(
            """
            <div class="signin-heading">
                Sign In
            </div>
            """
        )

        default_email = st.session_state.get(
            "company_email",
            "",
        )

        company_email = st.text_input(
            "Company Email",
            value=default_email,
            placeholder="Enter company email",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
        )

        col_left, col_center, col_right = st.columns([2, 1, 2])

        with col_center:

            if st.button(
                "Sign In",
                use_container_width=True,
            ):

                authenticated, matched_company_name = (
                    authenticate_recruiter(
                        company_email,
                        password,
                    )
                )

                if authenticated:

                    st.session_state["user_role"] = "Recruiter"

                    st.session_state["company_email"] = (
                        company_email.strip()
                    )

                    st.session_state["company_name"] = (
                        matched_company_name
                    )

                    st.session_state["page"] = "Candidate Data"

                    st.rerun()

                else:

                    st.error(
                        "Invalid company email or password."
                    )

        return True

    # =========================================================
    # CANDIDATE DATA
    # =========================================================

    elif page == "Candidate Data":

        candidate_logo_base64 = get_image_as_base64(
            "assets/logo.png"
        )

        _render_html(
            f"""
            <div class="candidate-data-hero">
                <img src="data:image/png;base64,{candidate_logo_base64}" class="candidate-data-logo">
                <div class="candidate-data-ai-title">AI Resume Analyzer</div>
                <div class="candidate-data-title">Upload Candidate Data</div>
            </div>
            """
        )

        col1, col2 = st.columns(2)

        with col1:

            _render_html(
                """
                <div class="candidate-option-card">
                    <h3>🤖 AI Resume Processing</h3>
                    <p>Combine multiple candidate resumes into a dataset.</p>
                </div>
                """
            )

            if st.button(
                "AI Resume Processing",
                use_container_width=True,
            ):

                st.session_state[
                    "candidate_data_option"
                ] = "AI Resume Processing"

                st.rerun()

        with col2:

            _render_html(
                """
                <div class="candidate-option-card">
                    <h3>📁 Choose Your Files</h3>
                    <p>Directly upload candidate resume files for screening.</p>
                </div>
                """
            )

            if st.button(
                "Choose Your Files",
                use_container_width=True,
            ):

                st.session_state[
                    "candidate_data_option"
                ] = "Choose Your Files"

                st.rerun()

        selected_option = st.session_state.get(
            "candidate_data_option"
        )

        # -----------------------------------------------------
        # AI RESUME PROCESSING
        # -----------------------------------------------------

        if selected_option == "AI Resume Processing":

            _render_html(
                """
                <div class="candidate-work-area">
                    <div class="candidate-work-title">
                        AI Resume Processing
                    </div>
                    <div class="candidate-work-subtitle">
                        Combine Multiple Candidate Resumes into Dataset
                    </div>
                </div>
                """
            )

            uploaded_files = st.file_uploader(
                "Select Multiple Candidate Resumes",
                type=["pdf", "docx", "csv"],
                accept_multiple_files=True,
                key="ai_resume_processing_upload",
            )

            if uploaded_files:

                processed_candidates = []

                for file in uploaded_files:

                    if file.name.lower().endswith(".csv"):

                        try:

                            file.seek(0)

                            df = pd.read_csv(file)

                            for _, row in df.iterrows():

                                candidate_row = build_candidate_from_dataset_row(
                                    row,
                                    len(processed_candidates) + 1,
                                )

                                processed_candidates.append(
                                    {
                                        "Candidate File": candidate_row["Candidate"],
                                        "Experience (Years)": candidate_row["Experience (Years)"],
                                        "Education": candidate_row["Education"],
                                        "Skills": candidate_row["Skills"],
                                        "Resume Text": candidate_row["Resume Text"],
                                    }
                                )

                        except Exception as e:

                            st.error(
                                f"Error reading CSV file {file.name}: {e}"
                            )

                    else:

                        extracted_text = extract_text_from_resume(
                            file
                        )

                        cleaned_text = preprocess_text(
                            extracted_text
                        )

                        candidate_skills = extract_skills(
                            cleaned_text
                        )

                        experience_years = extract_experience_years(
                            cleaned_text
                        )

                        education = extract_education(
                            cleaned_text
                        )

                        processed_candidates.append(
                            {
                                "Candidate File": file.name,
                                "Experience (Years)": experience_years,
                                "Education": education,
                                "Skills": ", ".join(
                                    candidate_skills
                                ),
                                "Resume Text": extracted_text.strip(),
                            }
                        )

                created_dataset = pd.DataFrame(
                    processed_candidates
                )

                st.session_state[
                    "created_candidate_dataset"
                ] = created_dataset

                st.write("")

                _render_html(
                    f"""
                    <div style="font-size: 22px; font-weight: 700; color: #123b7a; margin-bottom: 15px;">
                        {len(uploaded_files)} Files Selected ({len(processed_candidates)} Candidates)
                    </div>
                    """
                )

                _render_html(
                    """
                    <div style="font-size: 20px; font-weight: 700; color: #123b7a; margin-bottom: 12px;">
                        Selected Resumes
                    </div>
                    """
                )

                for file in uploaded_files:

                    _render_html(
                        f"""
                        <div class="uploaded-file-card">
                            📄 {file.name}
                        </div>
                        """
                    )

                st.write("")

                saved_project_folder = (
                    PROJECT_ROOT / "DATA" / "saved_project"
                )

                saved_project_folder.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                dataset_file_path = (
                    saved_project_folder / "selected_resume_dataset.csv"
                )

                created_dataset.to_csv(
                    dataset_file_path,
                    index=False,
                    encoding="utf-8-sig",
                )

                st.session_state[
                    "saved_dataset_path"
                ] = dataset_file_path

                _render_html(
                    """
                    <div class="dataset-title">
                        Selected Resume Dataset
                    </div>
                    """
                )

                _render_html(
                    """
                    <div class="dataset-file-card">
                        📄 selected_resume_dataset.csv
                    </div>
                    """
                )

                with open(
                    dataset_file_path,
                    "rb",
                ) as dataset_file:

                    dataset_bytes = dataset_file.read()

                col_d1, col_d2, col_d3 = st.columns(
                    [2, 1, 2]
                )

                with col_d2:

                    st.download_button(
                        label="Open / Download Dataset",
                        data=dataset_bytes,
                        file_name="selected_resume_dataset.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

                st.write("")

                col_n1, col_n2, col_n3 = st.columns(
                    [2, 1, 2]
                )

                with col_n2:

                    if st.button(
                        "Next: Job Description →",
                        use_container_width=True,
                    ):

                        st.session_state[
                            "candidate_source"
                        ] = "Upload Resumes"

                        st.session_state[
                            "uploaded_resumes"
                        ] = uploaded_files

                        st.session_state[
                            "page"
                        ] = "Job Description"

                        st.rerun()

        # -----------------------------------------------------
        # CHOOSE YOUR FILES
        # -----------------------------------------------------

        elif selected_option == "Choose Your Files":

            _render_html(
                """
                <div class="candidate-work-area">
                    <div class="candidate-work-title">
                        Choose Your Files
                    </div>
                    <div class="candidate-work-subtitle">
                        Upload candidate resumes for automated screening and ranking.
                    </div>
                </div>
                """
            )

            direct_uploaded_files = st.file_uploader(
                "Choose Candidate Resume Files",
                type=["pdf", "docx", "csv"],
                accept_multiple_files=True,
                key="direct_resume_upload",
            )

            if direct_uploaded_files:

                st.session_state[
                    "uploaded_resumes"
                ] = direct_uploaded_files

                _render_html(
                    f"""
                    <div style="font-size: 22px; font-weight: 700; color: #123b7a; margin-bottom: 15px;">
                        {len(direct_uploaded_files)} Resumes Selected
                    </div>
                    """
                )

                _render_html(
                    """
                    <div style="font-size: 20px; font-weight: 700; color: #123b7a; margin-bottom: 12px;">
                        Selected Resumes
                    </div>
                    """
                )

                for file in direct_uploaded_files:

                    _render_html(
                        f"""
                        <div class="uploaded-file-card">
                            📄 {file.name}
                        </div>
                        """
                    )

                processed_candidates = []

                for file in direct_uploaded_files:

                    if file.name.lower().endswith(".csv"):

                        try:

                            file.seek(0)

                            df = pd.read_csv(file)

                            for _, row in df.iterrows():

                                processed_candidates.append(
                                    build_candidate_from_dataset_row(
                                        row,
                                        len(processed_candidates) + 1,
                                    )
                                )

                        except Exception as e:

                            st.error(
                                f"Error reading CSV file: {e}"
                            )

                    else:

                        extracted_text = extract_text_from_resume(
                            file
                        )

                        cleaned_text = preprocess_text(
                            extracted_text
                        )

                        candidate_skills = extract_skills(
                            cleaned_text
                        )

                        experience_years = (
                            extract_experience_years(
                                cleaned_text
                            )
                        )

                        education = extract_education(
                            cleaned_text
                        )

                        processed_candidates.append(
                            {
                                "Candidate": (
                                    f"Candidate #{len(processed_candidates) + 1} "
                                    f"({file.name})"
                                ),
                                "Experience (Years)": experience_years,
                                "Education": education,
                                "Skills": ", ".join(
                                    candidate_skills
                                ),
                                "Resume Text": (
                                    extracted_text.strip()
                                ),
                            }
                        )

                if processed_candidates:

                    created_dataset = pd.DataFrame(
                        processed_candidates
                    )

                    st.session_state[
                        "created_candidate_dataset"
                    ] = created_dataset

                    st.success(
                        "Candidate resumes processed successfully!"
                    )

            st.write("")

            col_next1, col_next2, col_next3 = st.columns(
                [2, 1, 2]
            )

            with col_next2:

                if st.button(
                    "Next: Job Description →",
                    use_container_width=True,
                    key="choose_files_next_btn",
                ):

                    st.session_state[
                        "candidate_source"
                    ] = "Direct Upload"

                    st.session_state[
                        "page"
                    ] = "Job Description"

                    st.rerun()

        return True

    # =========================================================
    # JOB DESCRIPTION
    # =========================================================

    elif page == "Job Description":

        job_logo_base64 = get_image_as_base64(
            "assets/logo.png"
        )

        _render_html(
            f"""
            <div class="job-hero">
                <img src="data:image/png;base64,{job_logo_base64}" class="job-hero-logo">
                <div class="job-hero-subtext">AI Resume Analyzer</div>
                <div class="job-hero-title">Job Description</div>
                <div class="job-hero-subtext">
                    Define the skills and requirements needed for the position
                </div>
            </div>
            """
        )

        _render_html(
            '<div class="job-section-heading">Enter Job Requirements:</div>'
        )

        job_description = st.text_area(
            "Job Description",
            placeholder=(
                "Example: Looking for a Data Analyst with skills "
                "in Python, SQL, Pandas, Power BI and Data Analysis..."
            ),
            height=220,
            label_visibility="collapsed",
        )

        st.write("")

        btn_l, btn_center, btn_r = st.columns(
            [3, 2, 3]
        )

        with btn_center:

            if st.button(
                "Submit",
                use_container_width=True,
                type="primary",
            ):

                if job_description.strip():

                    job_cleaned_text = preprocess_text(
                        job_description
                    )

                    job_skills = extract_skills(
                        job_cleaned_text
                    )

                    st.session_state[
                        "job_skills"
                    ] = job_skills

                    st.session_state[
                        "job_description_text"
                    ] = job_description

                    st.success(
                        "Job description submitted successfully!"
                    )

                else:

                    st.warning(
                        "Please enter a job description before submitting."
                    )

        if (
            "job_skills" in st.session_state
            and st.session_state["job_skills"]
        ):

            st.write("")

            st.subheader(
                "🎯 Required Skills Detected"
            )

            st.info(
                ", ".join(
                    st.session_state["job_skills"]
                )
            )

        st.write("")
        st.write("")

        col_n1, col_n2, col_n3 = st.columns(
            [2, 1, 2]
        )

        with col_n2:

            if st.button(
                "Next: Candidate Ranking →",
                use_container_width=True,
                on_click=navigate_to,
                args=("Candidate Ranking",),
            ):
                pass

        return True

    # =========================================================
    # CANDIDATE RANKING
    # =========================================================

    elif page == "Candidate Ranking":

        ranking_logo_base64 = get_image_as_base64(
            "assets/logo.png"
        )

        _render_html(
            f"""
            <div class="page-hero" style="text-align: center;">
                <img src="data:image/png;base64,{ranking_logo_base64}" style="width: 145px; height: 145px; object-fit: contain; display: block; margin: 0 auto 10px auto;">
                <div class="job-hero-subtext">AI Resume Analyzer</div>
                <h1 style="text-align: center;">Candidate Ranking</h1>
                <p style="text-align: center; max-width: 800px; margin: 0 auto; font-weight: bold;">
                    Compare candidates and identify their overall suitability for the job.
                </p>
            </div>
            """
        )

        if (
            "job_skills" not in st.session_state
            or not st.session_state["job_skills"]
        ):

            st.warning(
                "Please enter a Job Description first before ranking candidates."
            )

            job_skills = []

        else:

            job_skills = st.session_state[
                "job_skills"
            ]

            st.write(
                "Required Job Skills:"
            )

            st.info(
                ", ".join(job_skills)
            )

        candidates_df = None

        if (
            "created_candidate_dataset"
            in st.session_state
            and isinstance(
                st.session_state[
                    "created_candidate_dataset"
                ],
                pd.DataFrame,
            )
        ):

            candidates_df = st.session_state[
                "created_candidate_dataset"
            ].copy()

        elif (
            "candidate_dataset"
            in st.session_state
            and isinstance(
                st.session_state[
                    "candidate_dataset"
                ],
                pd.DataFrame,
            )
        ):

            candidates_df = st.session_state[
                "candidate_dataset"
            ].copy()

        if (
            candidates_df is not None
            and not candidates_df.empty
        ):

            ranking_results = []

            for idx, row in candidates_df.iterrows():

                candidate_name = row.get(
                    "Candidate",
                    row.get(
                        "Candidate File",
                        f"Candidate #{idx + 1}",
                    ),
                )

                candidate_skills = parse_skills_from_csv(
                    row.get(
                        "Skills",
                        "",
                    )
                )

                try:

                    experience_years = float(
                        row.get(
                            "Experience (Years)",
                            0,
                        )
                    )

                except (
                    ValueError,
                    TypeError,
                ):

                    experience_years = (
                        extract_experience_number(
                            row.get(
                                "Experience (Years)",
                                0,
                            )
                        )
                    )

                education = str(
                    row.get(
                        "Education",
                        "",
                    )
                ).lower().strip()

                edu_level = education_to_number(
                    education
                )

                education_score = min(
                    (edu_level / 4.0) * 100,
                    100,
                )

                experience_score = min(
                    (experience_years / 5.0) * 100,
                    100,
                )

                if job_skills:

                    (
                        matched_skills,
                        missing_skills,
                        match_percentage,
                    ) = calculate_skill_match(
                        candidate_skills,
                        job_skills,
                    )

                else:

                    match_percentage = 0.0

                    matched_skills = []

                    missing_skills = []

                overall_score = (
                    (match_percentage * 0.60)
                    + (experience_score * 0.25)
                    + (education_score * 0.15)
                )

                ranking_results.append(
                    {
                        "Rank": 0,
                        "Candidate": candidate_name,
                        "Experience (Years)": experience_years,
                        "Education": education,
                        "Education Score": round(
                            education_score,
                            2,
                        ),
                        "Experience Score": round(
                            experience_score,
                            2,
                        ),
                        "Skills": ", ".join(
                            candidate_skills
                        ),
                        "Matched Skills": ", ".join(
                            matched_skills
                        ),
                        "Missing Skills": ", ".join(
                            missing_skills
                        ),
                        "Match Percentage": round(
                            match_percentage,
                            2,
                        ),
                        "Overall Suitability Score": round(
                            overall_score,
                            2,
                        ),
                    }
                )

            ranking_results = sorted(
                ranking_results,
                key=lambda x: x[
                    "Overall Suitability Score"
                ],
                reverse=True,
            )

            for index, result in enumerate(
                ranking_results,
                start=1,
            ):

                result["Rank"] = index

            st.session_state[
                "ranking_results"
            ] = ranking_results

            st.subheader(
                "Candidate Ranking Results"
            )

            st.dataframe(
                ranking_results,
                use_container_width=True,
            )

            st.subheader(
                "Top 50 Candidates Suitability Chart"
            )

            ranking_df = pd.DataFrame(
                ranking_results
            )

            top_50_candidates = ranking_df.head(
                50
            )

            st.bar_chart(
                data=top_50_candidates,
                x="Candidate",
                y="Overall Suitability Score",
                use_container_width=True,
            )

            st.write("")

            col_n1, col_n2, col_n3 = st.columns(
                [2, 1, 2]
            )

            with col_n2:

                if st.button(
                    "Next: Analytics →",
                    use_container_width=True,
                ):

                    st.session_state[
                        "page"
                    ] = "Analytics"

                    st.rerun()

        else:

            st.warning(
                "No candidates are available for ranking. "
                "Please upload resumes or load a project first."
            )

        return True

    # =========================================================
    # ANALYTICS
    # =========================================================

    elif page == "Analytics":

        ranking_results = st.session_state.get(
            "ranking_results",
            [],
        )

        if ranking_results:

            analytics_logo_base64 = get_image_as_base64(
                "assets/logo.png"
            )

            if analytics_logo_base64:

                logo_html = (
                    f'<img src="data:image/png;base64,{analytics_logo_base64}" '
                    f'style="width: 145px; height: 145px; object-fit: contain; '
                    f'display: block; margin: 0 auto;" />'
                )

            else:

                logo_html = (
                    '<div style="font-size: 40px; margin-bottom: 5px;">📊</div>'
                )

            _render_html(
                f"""
                <div style="background: linear-gradient(135deg, #111827, #312e81); padding: 25px 30px 28px 30px; border-radius: 22px; text-align: center; margin-bottom: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    {logo_html}
                    <div style="color: #cbd5e1; font-size: 18px; font-weight: 600; margin-top: 4px; margin-bottom: 8px;">
                        AI Resume Analyzer
                    </div>
                    <h1 style="color: white; font-size: 38px; font-weight: 800; margin: 0 0 8px 0;">
                        Candidate Analytics
                    </h1>
                    <p style="color: #cbd5e1; font-size: 16px; margin: 0; font-weight: 600;">
                        Explore candidate experience and overall screening insights to better understand candidate suitability for the job requirements.
                    </p>
                </div>
                """
            )

            total_candidates = len(
                ranking_results
            )

            experience_values = [
                result.get(
                    "Experience (Years)",
                    0,
                )
                for result in ranking_results
            ]

            average_experience = (
                sum(experience_values)
                / len(experience_values)
                if experience_values
                else 0.0
            )

            _render_html(
                f"""
                <h3 style="font-size: 22px; font-weight: 700; color: #1e293b; margin-bottom: 10px;">
                    Total Candidates: <span style="color: #16a34a;">{total_candidates}</span>
                </h3>
                """
            )

            _render_html(
                f"""
                <h3 style="font-size: 22px; font-weight: 700; color: #1e293b; margin-bottom: 25px;">
                    Average Experience: <span style="color: #16a34a;">{round(average_experience, 2)} years</span>
                </h3>
                """
            )

            _render_html(
                """
                <h3 style="font-size: 22px; font-weight: 700; color: #1e293b; margin-bottom: 15px;">
                    Top 20 Candidates:
                </h3>
                """
            )

            for result in ranking_results[:20]:

                candidate_id = result.get(
                    "Candidate",
                    "Unknown",
                )

                suitability_score = result.get(
                    "Overall Suitability Score",
                    "N/A",
                )

                _render_html(
                    f"""
                    <div style="font-size: 18px; font-weight: 500; margin-bottom: 8px; color: #334155;">
                        • <strong>{candidate_id}</strong> &nbsp;—&nbsp; <span style="color: #2563eb; font-weight: 600;">Suitability Score: {suitability_score}</span>
                    </div>
                    """
                )

            st.markdown("---")
            st.subheader("🔎 Explainable Candidate Ranking")
            st.caption(
                "Understand how each candidate's skills, experience, "
                "and education contributed to their final ranking."
            )

            for result in ranking_results:
                rank = result.get("Rank", "N/A")
                candidate = result.get("Candidate", "Unknown")
                overall = float(
                    result.get("Overall Suitability Score", 0)
                )
                skill_match = float(
                    result.get("Match Percentage", 0)
                )
                experience_score = float(
                    result.get("Experience Score", 0)
                )
                education_score = float(
                    result.get("Education Score", 0)
                )

                skill_contribution = skill_match * 0.60
                experience_contribution = experience_score * 0.25
                education_contribution = education_score * 0.15

                with st.expander(
                    f"Rank #{rank} — {candidate} | "
                    f"Score: {overall:.2f}/100"
                ):
                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Skill Match",
                        f"{skill_match:.1f}%",
                        f"{skill_contribution:.2f} weighted points",
                    )
                    col2.metric(
                        "Experience Score",
                        f"{experience_score:.1f}%",
                        f"{experience_contribution:.2f} weighted points",
                    )
                    col3.metric(
                        "Education Score",
                        f"{education_score:.1f}%",
                        f"{education_contribution:.2f} weighted points",
                    )

                    st.markdown("**Why this candidate received this rank**")

                    reasons = []

                    if skill_match >= 80:
                        reasons.append(
                            "Strong alignment with the required job skills."
                        )
                    elif skill_match >= 50:
                        reasons.append(
                            "Moderate skill alignment; some required skills "
                            "may be missing."
                        )
                    else:
                        reasons.append(
                            "Low skill alignment is limiting the overall score."
                        )

                    if experience_score >= 80:
                        reasons.append(
                            "Experience makes a strong contribution to the score."
                        )
                    elif experience_score < 40:
                        reasons.append(
                            "Experience contributes relatively few points "
                            "to the final score."
                        )

                    if education_score >= 75:
                        reasons.append(
                            "Education makes a strong contribution to the score."
                        )
                    elif education_score < 50:
                        reasons.append(
                            "Education contributes relatively few points "
                            "to the final score."
                        )

                    for reason in reasons:
                        st.write(f"• {reason}")

                    matched = result.get("Matched Skills", "")
                    missing = result.get("Missing Skills", "")

                    st.markdown("**Matched required skills**")
                    st.write(matched if matched else "No required skills matched.")

                    st.markdown("**Missing required skills**")
                    st.write(missing if missing else "No required skills missing.")

                    st.markdown("**Score breakdown**")
                    st.write(
                        f"Skill contribution: {skill_contribution:.2f} / 60"
                    )
                    st.write(
                        f"Experience contribution: "
                        f"{experience_contribution:.2f} / 25"
                    )
                    st.write(
                        f"Education contribution: "
                        f"{education_contribution:.2f} / 15"
                    )

                    st.info(
                        f"The candidate's overall suitability score is "
                        f"{overall:.2f}/100. Rank is determined by comparing "
                        "this score with the scores of other candidates."
                    )

        else:

            st.info(
                "Please complete candidate ranking first to view analytics."
            )

        st.markdown(
            "<br>",
            unsafe_allow_html=True,
        )

        st.write("")

        col_n1, col_n2, col_n3 = st.columns(
            [3, 1, 3]
        )

        with col_n2:

            if st.button(
                "Next: Final Report →",
                use_container_width=True,
            ):

                st.session_state[
                    "page"
                ] = "Final Report"

                st.rerun()

        return True

    # =========================================================
    # FINAL REPORT
    # =========================================================

    elif page in [
        "Reports",
        "Final Report",
        "Final Screening",
    ]:

        report_logo_base64 = get_image_as_base64(
            "assets/logo.png"
        )

        if report_logo_base64:

            logo_html = (
                f'<img src="data:image/png;base64,{report_logo_base64}" '
                f'style="width: 120px; height: 120px; object-fit: contain; '
                f'display: block; margin: 0 auto 10px auto;">'
            )

        else:

            logo_html = (
                '<div class="hero-logo">📄</div>'
            )

        ranking_results = st.session_state.get(
            "ranking_results",
            [],
        )

        total_candidates = (
            len(ranking_results)
            if ranking_results
            else 0
        )

        top_candidate_name = (
            ranking_results[0].get(
                "Candidate",
                "N/A",
            )
            if ranking_results
            else "N/A"
        )

        top_score = (
            ranking_results[0].get(
                "Overall Suitability Score",
                0,
            )
            if ranking_results
            else 0
        )

        job_skills = (
            ", ".join(
                st.session_state.get(
                    "job_skills",
                    [],
                )
            )
            or "None specified"
        )

        _render_html(
            f"""
            <div class="hero-container">
                {logo_html}
                <div class="hero-tagline">AI Resume Analyzer</div>
                <h1 class="hero-title">Final Report</h1>
                <p style="text-align: center; margin-left: auto; margin-right: auto; max-width: 800px; color: #d1d7e0; font-size: 16px; font-weight: 600; line-height: 1.5;">
                    View a clear and concise summary of the final candidate screening results for an overall understanding of the screening process and its outcomes.
                </p>
            </div>
            """
        )

        _render_html(
            f"""
            <div class="report-title">Final Screening Report</div>
            <div class="metric-row"><b>Total Candidates Screened:</b> <span class="metric-highlight">{total_candidates}</span></div>
            <div class="metric-row"><b>Top-Ranked Candidate:</b> {top_candidate_name}</div>
            <div class="metric-row"><b>Highest Suitability Score:</b> <span class="metric-highlight">{top_score}</span></div>
            <div class="metric-row"><b>Job Skills Considered:</b> {job_skills}</div>
            """
        )

        return True

    return False
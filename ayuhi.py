import streamlit as st

from frontend.components import (
    get_image_as_base64,
    load_css,
    resolve_project_file,
)
from frontend.views_employee import render_employee_view
from frontend.views_recruiter import render_recruiter_view


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon=str(resolve_project_file("assets/logo.png")),
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================================
# LOAD CUSTOM CSS
# =========================================================

load_css("assets/css/styles.css")


# =========================================================
# NAVIGATION
# =========================================================

def navigate_to(page_name):
    st.session_state["page"] = page_name
    st.rerun()


page = st.session_state.get("page", "Home")


# =========================================================
# HOME PAGE
# =========================================================

if page == "Home":

    # -----------------------------------------------------
    # LOGO
    # -----------------------------------------------------

    logo_base64 = get_image_as_base64("assets/logo.png")

    # -----------------------------------------------------
    # HERO SECTION
    # -----------------------------------------------------

    hero_html = f"""
    <div class="ayuhi-hero">
        <img
            src="data:image/png;base64,{logo_base64}"
            class="ayuhi-logo"
        >

        <div class="ayuhi-subtitle">
            AI Resume Analyzer
        </div>

        <div class="ayuhi-project-title">
            Automated Resume Screening and<br>
            Candidate Ranking Engine
        </div>

        <div class="ayuhi-description">
            A smart resume platform designed to analyze candidate skills,
            improve resume quality, and support recruiters in efficiently
            screening and ranking candidates based on job requirements.
        </div>
    </div>
    """

    st.html(hero_html)

    # =====================================================
    # KEY FEATURES
    # =====================================================

    with st.container(key="key-features"):

        st.markdown(
            '<div class="section-title">Key Features</div>',
            unsafe_allow_html=True,
        )

        st.html(
            """
            <div class="section-subtitle">
                A complete resume analysis and screening experience
                designed for both job seekers and recruiters.
            </div>
            """
        )

        # -------------------------------------------------
        # JOB SEEKER FEATURES
        # -------------------------------------------------

        st.markdown(
            '<div class="role-title">👤 For Job Seekers</div>',
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📄</div>
                    <h3>Resume Analysis</h3>
                    <p>
                        Upload your resume let the system extract and
                        analyze your education, skills, experience,
                        certifications, projects, and professional profile.
                    </p>
                </div>
                """
            )

        with col2:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">🔍</div>
                    <h3>Skill Gap Analysis</h3>
                    <p>
                        Identify important skills that may be missing
                        from your current profile and understand what
                        areas you can strengthen for future opportunities.
                    </p>
                </div>
                """
            )

        with col3:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">💡</div>
                    <h3>AI Resume Improvement</h3>
                    <p>
                        Get AI-powered suggestions to improve your resume
                        content, structure, skills, education, experience,
                        and overall professional presentation.
                    </p>
                </div>
                """
            )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📋</div>
                    <h3>Resume Profile Analysis</h3>
                    <p>
                        Review the information extracted from your resume,
                        including candidate name, education, skills,
                        experience, certifications, and projects.
                    </p>
                </div>
                """
            )

        with col2:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">🎯</div>
                    <h3>Personalized Recommendations</h3>
                    <p>
                        Receive personalized recommendations based on
                        your resume profile to help strengthen your
                        skills, experience, and overall professional profile.
                    </p>
                </div>
                """
            )

        with col3:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📊</div>
                    <h3>Resume Insights & Summary</h3>
                    <p>
                        Get a clear summary of your resume with key
                        insights into your skills, experience, education,
                        certifications, and areas that may need improvement.
                    </p>
                </div>
                """
            )

        # -------------------------------------------------
        # RECRUITER FEATURES
        # -------------------------------------------------

        st.markdown(
            '<div class="role-title">🏢 For Recruiters</div>',
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📝</div>
                    <h3>Job Requirement Analysis</h3>
                    <p>
                        Enter a job description and identify the skills
                        and requirements that are relevant for screening
                        candidates against the position.
                    </p>
                </div>
                """
            )

        with col2:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📂</div>
                    <h3>Candidate Screening</h3>
                    <p>
                        Upload multiple candidate resumes and organize
                        the screening process so that important candidate
                        information can be reviewed systematically.
                    </p>
                </div>
                """
            )

        with col3:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">🏆</div>
                    <h3>Candidate Ranking</h3>
                    <p>
                        Compare candidates according to skills, education
                        and experience and generate an overall suitability
                        score for the selected job requirements.
                    </p>
                </div>
                """
            )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📊</div>
                    <h3>Candidate Analytics</h3>
                    <p>
                        Explore screening information such as the number
                        of candidates, average experience and candidate-level
                        results to support the recruitment process.
                    </p>
                </div>
                """
            )

        with col2:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📋</div>
                    <h3>Final Screening Report</h3>
                    <p>
                        View a concise final report containing the screened
                        candidates, top-ranked candidate, highest suitability
                        score and skills considered for the position.
                    </p>
                </div>
                """
            )

        with col3:
            st.html(
                """
                <div class="feature-card">
                    <div class="feature-icon">📈</div>
                    <h3>Screening Insights</h3>
                    <p>
                        Review candidate-level scores, matched skills,
                        missing skills, education and experience to
                        understand the screening results.
                    </p>
                </div>
                """
            )

    # =====================================================
    # HOW IT WORKS
    # =====================================================

    with st.container(key="how-it-works"):

        st.html(
            """
            <div class="how-title">
                How It Works
            </div>
            """
        )

        st.html(
            """
            <div class="how-subtitle">
                A detailed workflow showing how AyuHI supports
                both sides of the hiring journey.
            </div>
            """
        )

        col1, col2 = st.columns(2)

        # -------------------------------------------------
        # JOB SEEKER WORKFLOW
        # -------------------------------------------------

        with col1:
            st.html(
                """
                <div class="workflow-container">

                    <div class="workflow-title">
                        👤 Job Seeker
                    </div>

                    <div class="workflow-step">
                        <b>1. Choose Job Seeker</b>
                        <span>
                            Enter the platform through the Job Seeker
                            option and access your personal resume
                            analysis area.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>2. Upload Your Resume</b>
                        <span>
                            Upload your resume so that the system can
                            read and analyze the available candidate
                            information.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>3. Analyze Your Profile</b>
                        <span>
                            AyuHI examines your skills, education and
                            experience and organizes the information
                            into useful insights.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>4. Identify Improvement Areas</b>
                        <span>
                            Review skill gaps and other areas that can
                            be strengthened to make your resume and
                            profile more suitable for opportunities.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>5. Improve Your Resume</b>
                        <span>
                            Review the suggestions generated from your
                            resume content and identify areas that can
                            be improved.
                        </span>
                    </div>

                </div>
                """
            )

        # -------------------------------------------------
        # RECRUITER WORKFLOW
        # -------------------------------------------------

        with col2:
            st.html(
                """
                <div class="workflow-container">

                    <div class="workflow-title">
                        🏢 Recruiter
                    </div>

                    <div class="workflow-step">
                        <b>1. Choose Recruiter</b>
                        <span>
                            Enter the recruiter area and provide the
                            company login information to access the
                            screening workflow.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>2. Add Candidate Data</b>
                        <span>
                            Upload candidate resumes or work with the
                            available candidate dataset for large-scale
                            screening.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>3. Add Job Requirements</b>
                        <span>
                            Enter the job description so that relevant
                            skills and requirements can be identified
                            for comparison.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>4. Analyze and Rank</b>
                        <span>
                            AyuHI compares candidate information with
                            the job requirements and calculates overall
                            suitability.
                        </span>
                    </div>

                    <div class="workflow-step">
                        <b>5. Review Results</b>
                        <span>
                            Use ranking, analytics and the final
                            screening report to understand the candidate
                            pool and screening outcome.
                        </span>
                    </div>

                </div>
                """
            )

    # =====================================================
    # FINAL CTA
    # =====================================================

    st.html(
        """
        <div class="final-cta">

            <h2>
                Ready to get started?
            </h2>

            <p>
                Start your smarter resume analysis and
                recruitment journey with AyuHI.
            </p>

        </div>
        """
    )

    col1, col2, col3 = st.columns([2, 1, 2])

    with col2:
        if st.button(
            "Get Started with AyuHI  →",
            use_container_width=True,
        ):
            navigate_to("Login")


# =========================================================
# LOGIN PAGE
# =========================================================

elif page == "Login":

    login_logo_base64 = get_image_as_base64("assets/logo.png")

    st.html(
        f"""
        <div class="login-hero">

            <h1>
                Welcome to
            </h1>

            <img
                src="data:image/png;base64,{login_logo_base64}"
                class="login-hero-logo"
            >

            <p>
                AI Resume Analyzer
            </p>

            <span>
                Choose how you want to use AyuHI
            </span>

        </div>
        """
    )

    st.markdown(
        "<div class='login-role-title'>I'm a</div>",
        unsafe_allow_html=True,
    )

    col_left, col_content, col_right = st.columns(
        [2.5, 5, 2.5]
    )

    with col_content:

        selected_role = st.radio(
            "Select your role",
            [
                "👤 EMPLOYEE",
                "🏢 RECRUITER",
            ],
            index=None,
            horizontal=True,
            label_visibility="collapsed",
        )

    if selected_role == "👤 EMPLOYEE":
        button_text = "Login as Employee"

    elif selected_role == "🏢 RECRUITER":
        button_text = "Login as Recruiter"

    else:
        button_text = "Login"

    st.write("")

    btn_l, btn_center, btn_r = st.columns(
        [2, 1, 2]
    )

    with btn_center:

        if st.button(
            button_text,
            use_container_width=True,
            type="primary",
        ):

            if selected_role == "👤 EMPLOYEE":

                st.session_state["user_role"] = "Employee"
                st.session_state["page"] = "Employee Authentication"
                st.rerun()

            elif selected_role == "🏢 RECRUITER":

                st.session_state["user_role"] = "Recruiter"
                st.session_state["page"] = "Recruiter Authentication"
                st.rerun()

            else:

                st.warning(
                    "Please select a role before logging in."
                )


# =========================================================
# EMPLOYEE PAGES
# =========================================================

elif page in [
    "Employee Authentication",
    "Employee Sign In",
    "Employee Create Account",
    "Upload Your Document",
    "Resume Analysis",
    "AI Resume Improvement",
]:

    render_employee_view(page)


# =========================================================
# RECRUITER PAGES
# =========================================================

elif page in [
    "Recruiter Authentication",
    "Recruiter Create Account",
    "Recruiter Sign In",
    "Candidate Data",
    "Job Description",
    "Candidate Ranking",
    "Analytics",
    "Reports",
    "Final Report",
    "Final Screening",
]:

    render_recruiter_view(
        page,
        navigate_to=navigate_to,
    )


# =========================================================
# UNKNOWN PAGE FALLBACK
# =========================================================

else:

    st.session_state["page"] = "Home"
    st.rerun()
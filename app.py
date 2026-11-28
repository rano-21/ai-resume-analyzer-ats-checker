import html
import importlib
import streamlit as st
import modules.resume_parser as resume_parser
import modules.information_extractor as information_extractor
import modules.ats_scorer as calculate_ats_score
import job_matcher as job_matcher
import modules.ai_assistant as ai_assistant
import modules.resume_exporter as resume_exporter
import database as db

importlib.reload(information_extractor)
importlib.reload(resume_parser)
importlib.reload(calculate_ats_score)
importlib.reload(job_matcher)
importlib.reload(ai_assistant)
importlib.reload(resume_exporter)
importlib.reload(db)

st.set_page_config(
    page_title="ResumeIQ — AI Resume Intelligence",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- REFINED DASHBOARD THEME & COMPONENT STYLING ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    /* Completely remove Streamlit sidebar & collapse toggle */
    section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"] {
        display: none;
    }

    /* Base canvas & font */
    html, body, .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        background: linear-gradient(180deg, #E2F4ED 0%, #F3FCF8 55%, #E6F5EF 100%);
        color: #09362E;
    }

    /* Hero banner */
    .hero-banner {
        background: linear-gradient(135deg, #072E27 0%, #0D4D42 60%, #0F766E 100%);
        color: #FFFFFF;
        padding: 30px 34px;
        border-radius: 22px;
        box-shadow: 0 12px 30px rgba(7, 46, 39, 0.16);
        margin-bottom: 22px;
        border: 1px solid rgba(255, 255, 255, 0.14);
    }
    .hero-pill {
        display: inline-block;
        background: rgba(167, 243, 208, 0.18);
        color: #A7F3D0;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0 0 6px 0;
        letter-spacing: -0.025em;
    }
    .hero-subtitle {
        font-size: 1rem;
        color: #D1FAE5;
        margin: 0;
        max-width: 760px;
        line-height: 1.55;
    }

    /* Section headings */
    .section-title {
        font-size: 1.32rem;
        font-weight: 800;
        color: #072E27;
        margin: 26px 0 12px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid #99DEC9;
        letter-spacing: -0.01em;
    }

    /* Snapshot KPI cards */
    .kpi-card {
        background: #FFFFFF;
        padding: 20px 24px;
        border-radius: 16px;
        border: 1px solid #CFEAE0;
        border-top: 4px solid #0D9488;
        box-shadow: 0 6px 20px rgba(7, 46, 39, 0.06);
        margin-bottom: 14px;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.85px;
        color: #4A6B63;
        margin-bottom: 6px;
    }
    .kpi-num {
        font-size: 2rem;
        font-weight: 800;
        color: #072E27;
        margin: 0;
        line-height: 1.15;
        word-break: break-word;
    }
    .kpi-file {
        font-size: 1.08rem;
        font-weight: 700;
        color: #072E27;
        margin: 4px 0 0 0;
        line-height: 1.35;
        word-break: break-word;
    }

    /* Native bordered containers styled as clean white cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        padding: 18px 22px;
        border-radius: 16px;
        border: 1px solid #CFEAE0 !important;
        box-shadow: 0 6px 20px rgba(7, 46, 39, 0.06);
        margin-bottom: 16px;
    }

    /* Skill pills / badges */
    .chip-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 8px;
        margin-bottom: 12px;
    }
    .chip-match {
        background: #DCFCE7;
        color: #14532D;
        border: 1px solid #86EFAC;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 600;
    }
    .chip-miss {
        background: #FEF3C7;
        color: #78350F;
        border: 1px solid #FCD34D;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 600;
    }
    .chip-skill {
        background: #E6F4F1;
        color: #072E27;
        border: 1px solid #B2DDD3;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 600;
    }

    /* Inputs & buttons */
    [data-testid="stFileUploader"] section {
        background-color: #FFFFFF !important;
        border: 1.5px dashed #0D9488 !important;
        border-radius: 14px !important;
    }
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #072E27 !important;
        border: 1px solid #B5DDD1 !important;
        border-radius: 12px !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #E3F3EC;
        border-radius: 10px 10px 0 0;
        padding: 10px 18px;
        font-weight: 700;
        color: #072E27;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #0F766E !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #072E27 0%, #0F5246 100%);
        color: #FFFFFF !important;
        border: none;
        border-radius: 10px;
        padding: 0.56rem 1.3rem;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(7, 46, 39, 0.15);
    }
    .stButton > button:hover {
        filter: brightness(1.08);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def section_title(text: str):
    st.markdown(f'<div class="section-title">{html.escape(text)}</div>', unsafe_allow_html=True)


def render_chips(items, chip_class="chip-skill", empty_text="None detected"):
    if not items:
        st.write(empty_text)
        return
    chips_html = "".join(
        f'<span class="{chip_class}">{html.escape(str(item))}</span>' for item in items
    )
    st.markdown(f'<div class="chip-wrap">{chips_html}</div>', unsafe_allow_html=True)


# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-pill">AI Resume Intelligence</div>
        <h1 class="hero-title">ResumeIQ Studio</h1>
        <p class="hero-subtitle">
            Score your resume for ATS readiness, benchmark skills against target roles,
            audit structure &amp; readability, and generate tailored rewrites in one dashboard.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- LOAD HISTORY SNAPSHOT ---
try:
    history_rows = db.get_resume_history()
except Exception:
    history_rows = []

total_resumes = len(history_rows)
avg_score = (
    round(sum(r["ats_score"] or 0 for r in history_rows) / total_resumes, 1)
    if total_resumes
    else 0
)

# --- STEP 1: UPLOAD & TARGET ROLE ---
section_title("Workspace Setup — Resume & Target Role")

up_col, jd_col = st.columns([1.05, 1.25], gap="large")
with up_col:
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF, DOCX, JPG, JPEG, PNG)",
        type=["pdf", "docx", "jpg", "jpeg", "png"],
        max_upload_size=500,
    )
with jd_col:
    job_description = st.text_area(
        "Target Job Description (Optional — for Skill Match & AI Role Advice)",
        height=152,
        placeholder="Paste the job posting here to compare required skills against your resume...",
        key="job_description_input",
    )

# --- STEP 2: DASHBOARD SNAPSHOT ---
section_title("Dashboard Overview")

active_name = uploaded_file.name if uploaded_file else "None uploaded"
active_cls = "kpi-num" if uploaded_file else "kpi-file"

k1, k2, k3 = st.columns(3, gap="medium")
with k1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Resumes</div>
            <p class="kpi-num">{total_resumes}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Average ATS Score</div>
            <p class="kpi-num">{avg_score}%</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Active File</div>
            <p class="{active_cls}">{html.escape(active_name)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- STEP 3: ANALYSIS WORKSPACE ---
if uploaded_file is not None:
    file_name = uploaded_file.name.lower()
    if file_name.endswith(".pdf"):
        resume_text = resume_parser.extract_pdf_text_with_ocr(uploaded_file)
    elif file_name.endswith(".docx"):
        resume_text = resume_parser.extract_docx_text(uploaded_file)
    elif file_name.endswith((".jpg", ".jpeg", ".png")):
        resume_text = resume_parser.extract_image_text(uploaded_file)
    else:
        resume_text = ""

    st.success(f"Uploaded **{uploaded_file.name}** — ready for analysis.")

    if resume_text.strip():
        personal_info = information_extractor.extract_personal_information(resume_text)
        skills = information_extractor.extract_skills(resume_text)
        education = information_extractor.extract_education(resume_text)
        projects_exp = information_extractor.extract_projects_and_experience(resume_text)
        certificates_exp = information_extractor.extract_certifications_and_achievements(resume_text)

        ats_result = calculate_ats_score.calculate_ats_score(
            personal_info=personal_info,
            skills=skills,
            education=education,
            project_experience=projects_exp,
            extra_details=certificates_exp,
            resume_text=resume_text,
        )

        resume_sig = f"{uploaded_file.name}:{len(resume_text)}:{hash(resume_text)}"
        if (
            st.session_state.get("saved_resume_sig") != resume_sig
            and st.session_state.get("suppress_auto_save_sig") != resume_sig
        ):
            resume_id = db.save_resume(uploaded_file.name, resume_text)
            db.save_ats_result(resume_id, ats_result)
            st.session_state["current_resume_id"] = resume_id
            st.session_state["saved_resume_sig"] = resume_sig

        current_resume_id = st.session_state.get("current_resume_id")

        readability = calculate_ats_score.check_text_readability(resume_text)
        symbol_check = calculate_ats_score.detect_unusual_symbols(resume_text)
        section_check = calculate_ats_score.detect_missing_sections(resume_text)
        quality_check = calculate_ats_score.analyze_content_quality(resume_text)

        section_title("Analysis Workspace")
        tab_ai, tab_audit, tab_profile = st.tabs(
            ["ATS, Job Match & AI Coach", "Formatting & Quality Audit", "Extracted Profile & Text"]
        )

        # --- TAB 1: ATS SCORE, JOB MATCH & GENERATIVE AI ---
        with tab_ai:
            ats_score_val = min(100, max(0, int(ats_result.get("ats_score", 0))))
            with st.container(border=True):
                st.markdown("### ATS Score & Diagnostic Breakdown")
                st.metric(label="Estimated ATS Score", value=f"{ats_score_val} / 100")
                st.progress(ats_score_val / 100)

                b_col, s_col = st.columns(2)
                with b_col:
                    st.write("**Score Breakdown:**")
                    for category, pts in ats_result["score_breakdown"].items():
                        st.write(f"- {category}: **{pts}**")
                with s_col:
                    st.write("**Improvement Suggestions:**")
                    if ats_result["suggestions"]:
                        for tip in ats_result["suggestions"]:
                            st.write(f"- {tip}")
                    else:
                        st.write("Your resume looks well-rounded!")

            if job_description and job_description.strip():
                match_result = job_matcher.compare_resume_with_job(resume_text, job_description)
                match_pct = float(match_result.get("match_percentage", 0) or 0)

                with st.container(border=True):
                    st.markdown("### Job Description Match & AI Advisor")
                    st.metric(label="Job Skill Match Score", value=f"{match_pct}%")
                    st.progress(min(1.0, max(0.0, match_pct / 100.0)))

                    m1, m2 = st.columns(2)
                    with m1:
                        st.write("**Matched Skills:**")
                        render_chips(
                            match_result.get("matched_skills", []),
                            chip_class="chip-match",
                            empty_text="No matching skills found",
                        )
                    with m2:
                        st.write("**Missing Skills (From Job Description):**")
                        render_chips(
                            match_result.get("missing_skills", []),
                            chip_class="chip-miss",
                            empty_text="You match all detected job skills!",
                        )

                    skill_weights = match_result.get("skill_weights", {})
                    if skill_weights:
                        with st.expander("View Skill Weights Breakdown"):
                            for skill_name, weight in skill_weights.items():
                                tag = (
                                    "Required (Weight: 2)"
                                    if weight >= 2
                                    else "Standard / Preferred (Weight: 1)"
                                )
                                status = (
                                    "Matched"
                                    if skill_name in match_result["matched_skills"]
                                    else "Missing"
                                )
                                st.write(f"- **{skill_name}** ({status}) — {tag}")

                    st.markdown("#### AI Job Match Advisor")
                    if not ai_assistant.is_ai_configured():
                        st.warning("GEMINI_API_KEY not found. Add it to your .env file and refresh.")
                    elif st.button("Get AI Job Match Advice", key="ai_job_advice_btn"):
                        with st.spinner("Evaluating your fit against the job description..."):
                            advice_text = ai_assistant.generate_job_match_advice(
                                resume_text=resume_text,
                                job_description=job_description,
                                match_result=match_result,
                            )
                            st.session_state["ai_job_advice"] = advice_text

                            if current_resume_id:
                                try:
                                    job_id = db.save_job_description(
                                        job_title="Target Role",
                                        company_name="Not Specified",
                                        description=job_description,
                                    )
                                    db.save_job_match(
                                        resume_id=current_resume_id,
                                        job_id=job_id,
                                        match_result=match_result,
                                        ai_advice=advice_text,
                                    )
                                except Exception as db_err:
                                    st.warning(f"Advice generated, but DB save failed: {db_err}")

                    if st.session_state.get("ai_job_advice"):
                        st.markdown(st.session_state["ai_job_advice"])

            with st.container(border=True):
                st.markdown("### Generative AI Coach")
                if not ai_assistant.is_ai_configured():
                    st.warning("GEMINI_API_KEY not found. Add it to your .env file and refresh.")
                else:
                    ai_c1, ai_c2 = st.columns(2)
                    with ai_c1:
                        if st.button("Generate AI Resume Feedback", key="gen_ai_feedback_btn"):
                            with st.spinner("Analyzing your resume with Gemini..."):
                                feedback_text = ai_assistant.generate_resume_feedback(
                                    resume_text=resume_text,
                                    ats_result=ats_result,
                                    job_description=job_description,
                                )
                                st.session_state["ai_feedback"] = feedback_text
                                if current_resume_id:
                                    try:
                                        db.save_ai_review(
                                            resume_id=current_resume_id,
                                            feedback=feedback_text,
                                            review_type="Resume Feedback",
                                        )
                                    except Exception as db_err:
                                        st.warning(f"Feedback generated, but DB save failed: {db_err}")
                    with ai_c2:
                        if st.button("Build Improved Resume", key="build_improved_resume_btn"):
                            with st.spinner("Rewriting and structuring your new resume..."):
                                improved_text = ai_assistant.generate_improved_resume(
                                    resume_text=resume_text,
                                    ats_result=ats_result,
                                    job_description=job_description,
                                )
                                st.session_state["improved_resume"] = improved_text
                                if current_resume_id:
                                    try:
                                        db.save_ai_review(
                                            resume_id=current_resume_id,
                                            feedback=improved_text,
                                            review_type="Upgraded Resume",
                                        )
                                    except Exception as db_err:
                                        st.warning(f"Resume built, but DB save failed: {db_err}")

                    if st.session_state.get("ai_feedback"):
                        st.markdown("#### AI Feedback & Suggestions")
                        st.markdown(st.session_state["ai_feedback"])

                    if st.session_state.get("improved_resume"):
                        improved_md = st.session_state["improved_resume"]
                        st.markdown("#### AI-Built Upgraded Resume")
                        st.markdown(improved_md)

                        pdf_bytes = resume_exporter.markdown_to_pdf_bytes(improved_md)
                        png_bytes = resume_exporter.markdown_to_png_bytes(improved_md)

                        dl1, dl2 = st.columns(2)
                        with dl1:
                            st.download_button(
                                label="Download Resume (.pdf)",
                                data=pdf_bytes,
                                file_name="ResumeIQ_Upgraded_Resume.pdf",
                                mime="application/pdf",
                                key="download_improved_resume_pdf",
                            )
                        with dl2:
                            st.download_button(
                                label="Download Resume (.png)",
                                data=png_bytes,
                                file_name="ResumeIQ_Upgraded_Resume.png",
                                mime="image/png",
                                key="download_improved_resume_png",
                            )

        # --- TAB 2: FORMATTING & QUALITY AUDIT ---
        with tab_audit:
            with st.container(border=True):
                st.markdown("### Text Readability")
                r1, r2 = st.columns(2)
                with r1:
                    st.metric(label="Readability Status", value=readability["status"])
                with r2:
                    pct = readability.get("readability_percentage")
                    st.metric(
                        label="Readability Score",
                        value=f"{pct}%" if pct is not None else "N/A",
                    )
                st.write(readability["message"])

            with st.container(border=True):
                st.markdown("### Resume Sections Check")
                s_left, s_right = st.columns(2)
                with s_left:
                    st.write("**Detected Sections:**")
                    if section_check["detected_sections"]:
                        for sec in section_check["detected_sections"]:
                            st.write(f"- {sec.title()}")
                    else:
                        st.write("No standard section headings detected")
                with s_right:
                    st.write("**Missing Sections:**")
                    if section_check["missing_sections"]:
                        for item in section_check["missing_sections"]:
                            st.write(f"- **{item['section']}:** {item['suggestion']}")
                    else:
                        st.write("All key sections are present!")

            with st.container(border=True):
                st.markdown("### Unusual Symbols Check")
                sy1, sy2, sy3 = st.columns(3)
                with sy1:
                    st.metric(label="Symbol Status", value=symbol_check["status"])
                with sy2:
                    st.metric(label="Unusual Symbol Count", value=symbol_check["symbol_count"])
                with sy3:
                    sym_pct = symbol_check.get("symbol_percentage")
                    st.metric(
                        label="Symbol Percentage",
                        value=f"{sym_pct}%" if sym_pct is not None else "N/A",
                    )
                st.write(symbol_check["message"])

            with st.container(border=True):
                st.markdown("### Content Quality Check")
                short_lines = quality_check.get("short_lines", [])
                q1, q2, q3 = st.columns(3)
                with q1:
                    st.metric(label="Quality Status", value=quality_check["status"])
                with q2:
                    st.metric(
                        label="Content Lines (3+ words)",
                        value=quality_check.get("total_content_lines", 0),
                    )
                with q3:
                    st.metric(label="Short Lines (<5 words)", value=len(short_lines))

                st.write(quality_check["message"])
                st.write(f"**Suggestion:** {quality_check['suggestion']}")

                if short_lines:
                    with st.expander("View Short Lines (<5 words)"):
                        for s_line in short_lines:
                            st.write(f"- {s_line}")

        # --- TAB 3: EXTRACTED PROFILE & TEXT ---
        with tab_profile:
            with st.container(border=True):
                st.markdown("### Personal Information & Skills")
                p1, p2 = st.columns(2)
                with p1:
                    st.write("**Email:**", personal_info["email"] or "Not found")
                    st.write("**Phone:**", personal_info["phone"] or "Not found")
                with p2:
                    st.write("**LinkedIn:**", personal_info["linkedin"] or "Not found")
                    st.write("**GitHub:**", personal_info["github"] or "Not found")

                sk1, sk2 = st.columns(2)
                with sk1:
                    st.write("**Technical Skills:**")
                    render_chips(skills.get("technical_skills", []), chip_class="chip-skill")
                with sk2:
                    st.write("**Soft Skills:**")
                    render_chips(skills.get("soft_skills", []), chip_class="chip-skill")

            with st.container(border=True):
                st.markdown("### Education, Projects & Experience")
                st.write("**Education:**")
                if education:
                    for item in education:
                        st.write(f"- {item}")
                else:
                    st.write("No education details detected")

                st.write("**Projects:**")
                if projects_exp["projects"]:
                    for item in projects_exp["projects"]:
                        st.write(f"- {item}")
                else:
                    st.write("No project details detected")

                st.write("**Experience:**")
                if projects_exp["experience"]:
                    for item in projects_exp["experience"]:
                        st.write(f"- {item}")
                else:
                    st.write("No experience details detected")

                st.write("**Certifications:**")
                if certificates_exp["certifications"]:
                    for item in certificates_exp["certifications"]:
                        st.write(f"- {item}")
                else:
                    st.write("No Certifications")

                st.write("**Achievements:**")
                if certificates_exp["achievements"]:
                    for item in certificates_exp["achievements"]:
                        st.write(f"- {item}")
                else:
                    st.write("No Achievements")

            with st.container(border=True):
                st.text_area(
                    "Extracted Resume Text",
                    resume_text,
                    height=280,
                    key="extracted_resume_text",
                )
    else:
        st.warning(
            "No selectable text was found in this file. It may be a scanned image PDF—try a text-based PDF or DOCX file."
        )

# --- STEP 4: SAVED RESUME HISTORY ---
section_title("Saved Resume History")

with st.container(border=True):
    try:
        if history_rows:
            st.dataframe(
                history_rows,
                width="stretch",
                hide_index=True,
                column_order=("filename", "uploaded_at", "ats_score"),
                column_config={
                    "filename": "Resume File",
                    "uploaded_at": "Uploaded At",
                    "ats_score": "ATS Score",
                },
            )

            options = {
                f"{row['filename']}  —  {row['uploaded_at']}  (Score: {row['ats_score'] or 0})": row
                for row in history_rows
            }
            act_col1, act_col2, act_col3 = st.columns([3.5, 1, 1], vertical_alignment="bottom")
            with act_col1:
                selected_label = st.selectbox(
                    "Select a saved resume to manage",
                    list(options.keys()),
                    key="history_row_selector",
                )
            with act_col2:
                if st.button("🗑️ Delete", key="delete_selected_row_btn", width="stretch"):
                    chosen_row = options[selected_label]
                    if db.delete_resume(chosen_row["resume_id"]):
                        current_sig = st.session_state.get("saved_resume_sig")
                        if current_sig:
                            st.session_state["suppress_auto_save_sig"] = current_sig
                        st.session_state.pop("current_resume_id", None)
                        st.session_state.pop("saved_resume_sig", None)
                        st.success(f"Deleted '{chosen_row['filename']}'.")
                        st.rerun()
                    else:
                        st.warning("Could not delete that record.")
            with act_col3:
                if st.button("Clear All", key="clear_all_history_btn", width="stretch"):
                    count = db.clear_all_history()
                    current_sig = st.session_state.get("saved_resume_sig")
                    if current_sig:
                        st.session_state["suppress_auto_save_sig"] = current_sig
                    st.session_state.pop("current_resume_id", None)
                    st.session_state.pop("saved_resume_sig", None)
                    st.success(f"Cleared {count} resume record(s).")
                    st.rerun()
        else:
            st.info("No resumes saved in MySQL yet.")
    except Exception as db_err:
        st.warning(f"Could not load resume history: {db_err}")
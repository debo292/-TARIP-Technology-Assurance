
import json
import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

from core.config import APP_NAME, VERSION, CONTROL_PATH, FRAMEWORK_PATH
from core.db import (
    init_db,
    save_assessment,
    list_assessments,
    save_risk,
    list_risks,
    save_ai_system,
    list_ai_systems,
)
from core.evidence import extract_text
from core.assurance import build_control_record
from core.reporting import records_to_csv, records_to_json
from modules.evidence import rule_assessment
from modules.risk import make_risk
from modules.ai_governance import assess_ai_system
from modules.cloud import CLOUD_CHECKS


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title=f"{APP_NAME} | Technology Assurance",
    page_icon="🛡️",
    layout="wide",
)

init_db()

controls = pd.read_csv(CONTROL_PATH).fillna("")
frameworks = pd.read_csv(FRAMEWORK_PATH).fillna("")


# ---------------------------------------------------------
# TARIP EXECUTIVE LIGHT THEME
# ---------------------------------------------------------

st.markdown(
    """
    <style>

    :root {
        --tarip-navy: #17365D;
        --tarip-blue: #2878B5;
        --tarip-ink: #1F2937;
        --tarip-secondary: #475569;
        --tarip-muted: #64748B;
        --tarip-border: #DCE3EB;
        --tarip-panel: #F5F7FA;
    }

    /* Main application background */

    .stApp,
    [data-testid="stAppViewContainer"] {
        background-color: #FFFFFF !important;
        color: #1F2937 !important;
    }

    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2.4rem;
        max-width: 1440px;
    }

    /* Main headings and text */

    h1, h2, h3, h4, h5,
    .stMarkdown,
    .stMarkdown p,
    .stMarkdown li,
    label,
    legend {
        color: #1F2937 !important;
    }

    h1 {
        color: #17365D !important;
        font-weight: 700 !important;
    }

    h2, h3 {
        color: #17365D !important;
        font-weight: 600 !important;
    }

    /* Captions */

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    .stCaption {
        color: #475569 !important;
        opacity: 1 !important;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background-color: #F5F7FA !important;
        border-right: 1px solid #DCE3EB;
    }

    [data-testid="stSidebar"] h1 {
        color: #17365D !important;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div {
        color: #334155;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #475569 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        color: #334155 !important;
        font-weight: 500;
        opacity: 1 !important;
    }

    /* Metric cards */

    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE3EB !important;
        padding: 16px !important;
        border-radius: 10px !important;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {
        color: #475569 !important;
        opacity: 1 !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: #17365D !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricDelta"] {
        color: #334155 !important;
    }

    /* Buttons */

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        background-color: #17365D !important;
        color: #FFFFFF !important;
        border: 1px solid #17365D !important;
        border-radius: 7px !important;
        font-weight: 600 !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background-color: #2878B5 !important;
        color: #FFFFFF !important;
        border-color: #2878B5 !important;
    }

    /* Input fields */

    .stTextInput label,
    .stTextArea label,
    .stSelectbox label,
    .stMultiSelect label,
    .stNumberInput label,
    .stSlider label,
    .stRadio label,
    .stFileUploader label {
        color: #1F2937 !important;
        font-weight: 500 !important;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input {
        background-color: #FFFFFF !important;
        color: #1F2937 !important;
        border: 1px solid #B8C5D3 !important;
    }

    [data-baseweb="select"] {
        background-color: #FFFFFF !important;
        color: #1F2937 !important;
    }

    [data-baseweb="select"] * {
        color: #1F2937 !important;
    }

    /* Tables */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #DCE3EB !important;
        border-radius: 8px !important;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE3EB !important;
        border-radius: 8px !important;
    }

    /* Alerts */

    [data-testid="stAlert"] {
        border-radius: 8px !important;
    }

    /* Dividers */

    hr {
        border-color: #DCE3EB !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------

st.sidebar.markdown("# 🛡️ TARIP")

st.sidebar.caption(
    f"Technology Assurance & Risk Intelligence Platform · v{VERSION}"
)

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Executive Dashboard",
        "Evidence Intelligence",
        "IT Control Assurance",
        "Technology Risk",
        "AI Governance",
        "Cloud Assurance",
        "Framework Library",
        "Audit Workpapers",
        "About & Methodology",
    ],
)

st.sidebar.divider()

st.sidebar.caption(
    "Independent portfolio prototype · Synthetic data only"
)


# ---------------------------------------------------------
# APPLICATION HEADER
# ---------------------------------------------------------

st.title("TARIP")

st.caption(
    "Technology Assurance · Risk Intelligence · AI Governance"
)

st.warning(
    "Portfolio prototype. Use synthetic or public information only. "
    "Automated and AI-assisted outputs require independent professional validation."
)


# ---------------------------------------------------------
# LOAD APPLICATION DATA
# ---------------------------------------------------------

assessments = list_assessments()
risks = list_risks()
ai_systems = list_ai_systems()


# ---------------------------------------------------------
# 1. EXECUTIVE DASHBOARD
# ---------------------------------------------------------

if page == "Executive Dashboard":

    st.subheader("Executive assurance overview")

    high_risks = sum(
        1 for risk in risks
        if risk["residual_score"] >= 15
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Control library", len(controls))
    c2.metric("Recorded workpapers", len(assessments))
    c3.metric("Technology risks", len(risks))
    c4.metric("AI systems inventoried", len(ai_systems))

    left, right = st.columns([1.2, 1])

    with left:

        st.markdown("### Control coverage")

        counts = (
            controls.groupby("domain")
            .size()
            .reset_index(name="Controls")
            .sort_values("Controls")
        )

        fig = px.bar(
            counts,
            x="Controls",
            y="domain",
            orientation="h",
            text="Controls",
            title="Controls by domain",
            template="plotly_white",
        )

        fig.update_layout(
            height=360,
            margin=dict(l=10, r=10, t=45, b=10),
            yaxis_title="",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#1F2937"),
            title_font_color="#17365D",
            xaxis=dict(
                gridcolor="#E2E8F0",
                zerolinecolor="#CBD5E1",
            ),
            yaxis=dict(
                gridcolor="#FFFFFF",
                tickfont=dict(color="#334155"),
            ),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    with right:

        st.markdown("### Risk posture")

        if risks:

            r_df = pd.DataFrame(risks)

            bands = (
                r_df["residual_score"]
                .apply(
                    lambda x:
                    "Critical" if x >= 20
                    else "High" if x >= 15
                    else "Moderate" if x >= 8
                    else "Low"
                )
                .value_counts()
                .rename_axis("Band")
                .reset_index(name="Risks")
            )

            pie_fig = px.pie(
                bands,
                names="Band",
                values="Risks",
                hole=0.55,
                template="plotly_white",
                color="Band",
                color_discrete_map={
                    "Critical": "#B91C1C",
                    "High": "#EA580C",
                    "Moderate": "#D97706",
                    "Low": "#15803D",
                },
            )

            pie_fig.update_layout(
                height=360,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(color="#1F2937"),
                title_font_color="#17365D",
                legend_title_text="Risk category",
            )

            st.plotly_chart(
                pie_fig,
                use_container_width=True,
            )

        else:

            st.info(
                "Add technology risks to populate the risk posture chart."
            )

    st.markdown("### Latest assurance activity")

    if assessments:

        activity = pd.DataFrame(
            [
                {
                    key: record[key]
                    for key in [
                        "id",
                        "created_at",
                        "module",
                        "title",
                        "status",
                    ]
                }
                for record in assessments[:8]
            ]
        )

        st.dataframe(
            activity,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info(
            "No workpapers recorded yet. Start with Evidence Intelligence "
            "or IT Control Assurance."
        )

    st.caption(
        "Dashboard metrics are calculated from records stored in the local SQLite database."
    )


# ---------------------------------------------------------
# 2. EVIDENCE INTELLIGENCE
# ---------------------------------------------------------

elif page == "Evidence Intelligence":

    st.subheader("Evidence Intelligence")

    st.write(
        "Extract evidence, map it to a control and produce a traceable "
        "preliminary triage record."
    )

    sample_dir = Path(__file__).parent / "sample_evidence"

    samples = sorted(
        path.name
        for path in sample_dir.glob("*")
        if path.is_file()
    )

    choice = st.selectbox(
        "Synthetic sample",
        ["— Select —"] + samples,
    )

    upload = st.file_uploader(
        "Upload evidence",
        type=["txt", "md", "csv", "json", "pdf"],
    )

    evidence_text = ""
    filename = ""

    if upload:

        try:
            evidence_text = extract_text(
                upload.name,
                upload.getvalue(),
            )

            filename = upload.name

        except Exception as error:

            st.error(str(error))

    elif choice != "— Select —":

        path = sample_dir / choice

        try:
            evidence_text = extract_text(
                path.name,
                path.read_bytes(),
            )

            filename = path.name

        except Exception as error:

            st.error(str(error))

    if evidence_text:

        st.caption(
            f"{filename} · {len(evidence_text):,} extracted characters"
        )

        with st.expander("Evidence preview"):

            st.text(evidence_text[:12000])

        selected = st.selectbox(
            "Related control",
            controls["control_name"].tolist(),
        )

        control = controls.loc[
            controls.control_name == selected
        ].iloc[0].to_dict()

        mode = st.radio(
            "Analysis method",
            [
                "Rule-assisted triage",
                "OpenAI-assisted analysis",
            ],
            horizontal=True,
        )

        st.caption(
            "OpenAI API usage is billed separately from ChatGPT subscriptions."
        )

        if st.button("Analyse evidence", type="primary"):

            with st.spinner("Preparing evidence assessment..."):

                try:

                    if mode == "Rule-assisted triage":

                        result = rule_assessment(
                            evidence_text,
                            control,
                        )

                    else:

                        from core.ai_engine import analyse_with_openai

                        result = analyse_with_openai(
                            evidence_text,
                            control,
                        )

                    result.update(
                        {
                            "evidence_file": filename,
                            "control_id": control["control_id"],
                            "control_name": control["control_name"],
                            "method": mode,
                            "evidence_sha256": hashlib.sha256(
                                evidence_text.encode()
                            ).hexdigest(),
                            "human_review_required": True,
                        }
                    )

                    rid = save_assessment(
                        "Evidence Intelligence",
                        f"{control['control_id']} · {filename}",
                        "Preliminary — review required",
                        result,
                    )

                    st.session_state["evidence_result"] = result

                    st.success(
                        f"Saved workpaper #{rid}."
                    )

                except Exception as error:

                    st.error(
                        f"Analysis could not be completed: {error}"
                    )

        if st.session_state.get("evidence_result"):

            result = st.session_state["evidence_result"]

            st.markdown("### Preliminary analysis")

            st.info(
                result.get(
                    "summary",
                    "Preliminary analysis; auditor review required.",
                )
            )

            sections = [
                ("Evidence observed", "evidence_observed"),
                ("Potential gaps", "potential_gaps"),
                ("Follow-up questions", "follow_up_questions"),
                ("Auditor actions", "auditor_actions"),
                ("Limitations", "limitations"),
            ]

            for label, key in sections:

                st.markdown(f"**{label}**")

                items = result.get(key, [])

                if items:

                    for item in items:

                        if isinstance(item, dict):

                            st.write(
                                f"- Line {item.get('line_reference', '?')}: "
                                f"{item.get('excerpt', '')} — "
                                f"{item.get('relevance', '')}"
                            )

                        else:

                            st.write(f"- {item}")

                else:

                    st.caption("None recorded.")

            st.download_button(
                "Download evidence assessment JSON",
                records_to_json([result]),
                "tarip_evidence_assessment.json",
                "application/json",
            )


# ---------------------------------------------------------
# 3. IT CONTROL ASSURANCE
# ---------------------------------------------------------

elif page == "IT Control Assurance":

    st.subheader("IT Control Assurance")

    selected = st.selectbox(
        "Select control",
        controls["control_name"].tolist(),
    )

    control = controls.loc[
        controls.control_name == selected
    ].iloc[0].to_dict()

    st.markdown(
        f"### {control['control_id']} · {control['control_name']}"
    )

    st.write("**Domain:**", control["domain"])
    st.write("**Control objective:**", control["control_objective"])
    st.write("**Risk statement:**", control["risk_statement"])

    a, b = st.columns(2)

    with a:

        st.markdown("**Design effectiveness procedure**")

        st.write(control["design_test"])

    with b:

        st.markdown("**Operating effectiveness procedure**")

        st.write(control["operating_test"])

    st.write(
        "**Expected evidence:**",
        control["evidence_requirements"],
    )

    st.write(
        "**Framework references:**",
        control["framework_refs"],
    )

    with st.form("control_assurance_form"):

        period = st.text_input(
            "Testing period",
            placeholder="e.g. Q3 2026",
        )

        sample = st.number_input(
            "Sample size",
            0,
            10000,
            0,
        )

        x, y = st.columns(2)

        with x:

            design = st.selectbox(
                "Design effectiveness",
                [
                    "Not tested",
                    "Effective",
                    "Partially effective",
                    "Ineffective",
                ],
            )

        with y:

            operating = st.selectbox(
                "Operating effectiveness",
                [
                    "Not tested",
                    "Effective",
                    "Partially effective",
                    "Ineffective",
                    "Unable to conclude",
                ],
            )

        observations = st.text_area("Evidence observations")
        exceptions = st.text_area("Exceptions identified")

        rationale = st.text_area(
            "Auditor rationale (required)"
        )

        reviewer = st.text_input("Reviewer initials")

        submit = st.form_submit_button(
            "Save assurance workpaper",
            type="primary",
        )

    if submit:

        try:

            record = build_control_record(
                control,
                period,
                int(sample),
                design,
                operating,
                observations,
                exceptions,
                rationale,
                reviewer,
            )

            rid = save_assessment(
                "IT Control Assurance",
                f"{control['control_id']} · {control['control_name']}",
                "Pending independent review",
                record,
            )

            st.success(
                f"Saved persistent workpaper #{rid}."
            )

            st.json(record)

        except ValueError as error:

            st.error(str(error))


# ---------------------------------------------------------
# 4. TECHNOLOGY RISK
# ---------------------------------------------------------

elif page == "Technology Risk":

    st.subheader("Technology Risk Register")

    st.caption(
        "Illustrative scoring: inherent risk = likelihood × impact. "
        "Residual risk = inherent risk reduced by the entered "
        "control-effectiveness percentage. This is a portfolio methodology, "
        "not a regulatory standard."
    )

    with st.form("risk_form"):

        title = st.text_input("Risk title")

        domain = st.selectbox(
            "Risk domain",
            controls.domain.unique().tolist(),
        )

        owner = st.text_input("Risk owner")

        a, b, c = st.columns(3)

        with a:

            likelihood = st.slider(
                "Likelihood",
                1,
                5,
                3,
            )

        with b:

            impact = st.slider(
                "Impact",
                1,
                5,
                3,
            )

        with c:

            effectiveness = st.slider(
                "Control effectiveness (%)",
                0,
                100,
                50,
                5,
            )

        treatment = st.selectbox(
            "Treatment",
            ["Mitigate", "Accept", "Transfer", "Avoid"],
        )

        status = st.selectbox(
            "Status",
            ["Open", "In progress", "Accepted", "Closed"],
        )

        notes = st.text_area(
            "Risk context / treatment notes"
        )

        submit = st.form_submit_button(
            "Calculate and save risk",
            type="primary",
        )

    if submit:

        if not title.strip():

            st.error("Risk title is required.")

        else:

            record = make_risk(
                title,
                domain,
                owner,
                likelihood,
                impact,
                effectiveness,
                treatment,
                status,
                notes,
            )

            rid = save_risk(record)

            st.success(f"Risk #{rid} saved.")

            st.write(
                f"**Inherent:** {record['inherent_score']} "
                f"({record['inherent_band']}) · "
                f"**Residual:** {record['residual_score']} "
                f"({record['residual_band']})"
            )

    risks = list_risks()

    if risks:

        df = pd.DataFrame(risks)

        st.markdown("### Registered risks")

        st.dataframe(
            df[
                [
                    "id",
                    "title",
                    "domain",
                    "owner",
                    "inherent_score",
                    "residual_score",
                    "treatment",
                    "status",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Export risk register CSV",
            df.to_csv(index=False),
            "tarip_risk_register.csv",
            "text/csv",
        )

    else:

        st.info("No risks recorded yet.")


# ---------------------------------------------------------
# 5. AI GOVERNANCE
# ---------------------------------------------------------

elif page == "AI Governance":

    st.subheader("AI Governance & Assurance")

    st.write(
        "Register AI systems and perform a structured preliminary "
        "risk classification. The scoring model is an illustrative "
        "triage mechanism, not a legal classification."
    )

    with st.form("ai_form"):

        name = st.text_input("AI system name")
        owner = st.text_input("Business owner")
        purpose = st.text_area("Purpose")
        use_case = st.text_area("Use case")

        a, b = st.columns(2)

        with a:

            data = st.selectbox(
                "Data sensitivity",
                [
                    "Public",
                    "Internal",
                    "Confidential",
                    "Highly sensitive",
                ],
            )

        with b:

            autonomy = st.selectbox(
                "Autonomy",
                [
                    "Human-supervised",
                    "Semi-autonomous",
                    "Autonomous",
                ],
            )

        impact = st.slider(
            "Potential impact",
            1,
            5,
            3,
        )

        exposure = st.slider(
            "Exposure / scale",
            1,
            5,
            3,
        )

        status = st.selectbox(
            "Lifecycle status",
            [
                "Proposed",
                "Pilot",
                "Production",
                "Retired",
            ],
        )

        controls_selected = st.multiselect(
            "Governance controls present",
            [
                "Named accountable owner",
                "Documented purpose and use limitation",
                "Data protection assessment",
                "Security assessment",
                "Human oversight",
                "Testing and validation",
                "Monitoring and logging",
                "Incident response process",
                "Third-party/model provider assessment",
                "Change and version management",
                "User transparency",
                "Fallback / shutdown mechanism",
            ],
        )

        submit = st.form_submit_button(
            "Classify and register AI system",
            type="primary",
        )

    if submit:

        if not name.strip() or not owner.strip():

            st.error(
                "AI system name and business owner are required."
            )

        else:

            record = assess_ai_system(
                name,
                owner,
                purpose,
                use_case,
                data,
                autonomy,
                impact,
                exposure,
                status,
                controls_selected,
            )

            rid = save_ai_system(record)

            st.success(
                f"AI system #{rid} registered."
            )

            st.write(
                f"**Preliminary score:** {record['risk_score']}/100 "
                f"· **Triage tier:** {record['tier']}"
            )

            st.write(
                "**Governance control coverage:**",
                f"{len(controls_selected)}/12 selected",
            )

            st.info(
                "The tier is a prototype screening indicator. Apply "
                "applicable law, organisational policy and qualified "
                "legal/risk review before decisions."
            )

    systems = list_ai_systems()

    if systems:

        st.markdown("### AI system inventory")

        st.dataframe(
            pd.DataFrame(
                [
                    {
                        key: system[key]
                        for key in [
                            "id",
                            "name",
                            "owner",
                            "use_case",
                            "risk_score",
                            "tier",
                            "status",
                        ]
                    }
                    for system in systems
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Export AI inventory JSON",
            records_to_json(systems),
            "tarip_ai_inventory.json",
            "application/json",
        )

    else:

        st.info("No AI systems registered yet.")


# ---------------------------------------------------------
# 6. CLOUD ASSURANCE
# ---------------------------------------------------------

elif page == "Cloud Assurance":

    st.subheader("Cloud Assurance")

    st.write(
        "Use this checklist to document a preliminary review of cloud "
        "control areas. It does not connect to cloud accounts or "
        "validate live configurations."
    )

    with st.form("cloud_form"):

        provider = st.selectbox(
            "Cloud environment",
            [
                "AWS",
                "Microsoft Azure",
                "Google Cloud",
                "Multi-cloud",
                "Other",
            ],
        )

        env = st.text_input(
            "Environment / account alias",
            placeholder="Synthetic environment name",
        )

        rows = []

        for cid, domain, objective in CLOUD_CHECKS:

            st.markdown(f"**{cid} · {domain}**")

            result = st.selectbox(
                objective,
                [
                    "Not assessed",
                    "Effective",
                    "Partially effective",
                    "Ineffective",
                    "Not applicable",
                ],
                key=f"cloud_{cid}",
            )

            evidence = st.text_input(
                "Evidence reference / notes",
                key=f"cloud_note_{cid}",
            )

            rows.append(
                {
                    "control_id": cid,
                    "domain": domain,
                    "result": result,
                    "evidence_reference": evidence,
                }
            )

        reviewer = st.text_input("Reviewer")

        submit = st.form_submit_button(
            "Save cloud assurance review",
            type="primary",
        )

    if submit:

        payload = {
            "provider": provider,
            "environment": env,
            "reviewer": reviewer,
            "checks": rows,
            "human_review_required": True,
        }

        rid = save_assessment(
            "Cloud Assurance",
            f"{provider} · {env or 'Environment not named'}",
            "Preliminary — review required",
            payload,
        )

        st.success(
            f"Cloud assurance review #{rid} saved."
        )

        st.download_button(
            "Download cloud review JSON",
            records_to_json([payload]),
            "tarip_cloud_assurance.json",
            "application/json",
        )


# ---------------------------------------------------------
# 7. FRAMEWORK LIBRARY
# ---------------------------------------------------------

elif page == "Framework Library":

    st.subheader("Framework Library")

    st.caption(
        "Mappings are illustrative and should be validated against "
        "authoritative framework publications and licensing terms."
    )

    selected_frameworks = st.multiselect(
        "Filter frameworks",
        frameworks.framework.unique().tolist(),
        default=frameworks.framework.unique().tolist(),
    )

    filtered = frameworks[
        frameworks.framework.isin(selected_frameworks)
    ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download framework mappings CSV",
        filtered.to_csv(index=False),
        "tarip_framework_mappings.csv",
        "text/csv",
    )


# ---------------------------------------------------------
# 8. AUDIT WORKPAPERS
# ---------------------------------------------------------

elif page == "Audit Workpapers":

    st.subheader("Persistent Audit Workpapers")

    records = list_assessments()

    if records:

        view = pd.DataFrame(
            [
                {
                    key: record[key]
                    for key in [
                        "id",
                        "created_at",
                        "module",
                        "title",
                        "status",
                    ]
                }
                for record in records
            ]
        )

        st.dataframe(
            view,
            use_container_width=True,
            hide_index=True,
        )

        chosen = st.selectbox(
            "Inspect workpaper ID",
            [record["id"] for record in records],
        )

        item = next(
            record
            for record in records
            if record["id"] == chosen
        )

        st.json(
            json.loads(item["payload"])
        )

        st.download_button(
            "Export all workpapers JSON",
            records_to_json(records),
            "tarip_audit_workpapers.json",
            "application/json",
        )

        st.download_button(
            "Export workpaper index CSV",
            records_to_csv(
                [
                    {
                        key: record[key]
                        for key in [
                            "id",
                            "created_at",
                            "module",
                            "title",
                            "status",
                        ]
                    }
                    for record in records
                ]
            ),
            "tarip_workpaper_index.csv",
            "text/csv",
        )

    else:

        st.info("No workpapers have been saved.")


# ---------------------------------------------------------
# 9. ABOUT AND METHODOLOGY
# ---------------------------------------------------------

else:

    st.subheader("About TARIP & Methodology")

    st.markdown(
        """
**TARIP** is an independent portfolio project exploring technology
assurance, cybersecurity control testing, technology risk management
and AI governance.

### Evidence handling

- Supports TXT, Markdown, CSV, JSON and text-based PDF extraction.
- Applies a 10 MB upload limit and 100-page PDF limit.
- Computes a SHA-256 hash of extracted evidence text for a repeatable
  content fingerprint.
- Hashing does not prove source authenticity, completeness or chain
  of custody.

### Risk methodology

- Inherent score = likelihood (1–5) × impact (1–5).
- Residual score = inherent score adjusted by the declared
  control-effectiveness percentage.
- Bands: Low (1–7), Moderate (8–14), High (15–19), Critical (20–25).
- This is an illustrative portfolio scoring model and must be
  calibrated before organisational use.

### AI governance

- AI system inventory, data sensitivity, autonomy, potential impact,
  exposure and governance-control checklist.
- Preliminary tiers are triage indicators, not determinations under
  the EU AI Act or any other law.

### Security and limitations

- Local SQLite persistence; no multi-user authentication or
  role-based access.
- Do not upload confidential employer, client, bank, customer or
  employee data.
- OpenAI API use is optional and separately billed. API calls send
  the supplied evidence text to the configured provider.
- AI outputs may be inaccurate and require human validation.
- Cloud module is a manual checklist; it does not connect to
  AWS/Azure APIs.
- Framework mappings are indicative; validate exact requirements
  against authoritative publications.
- Not a production audit platform, certification tool or
  regulatory compliance determination.
        """
    )

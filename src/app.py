import sys
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st


# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SRC_PATH = PROJECT_ROOT / "src"
DATA_PATH = PROJECT_ROOT / "data" / "cases.csv"
DOCS_PATH = PROJECT_ROOT / "docs"
AUDIT_LOG_PATH = DOCS_PATH / "model_audit_log.md"


# Make sure src can be imported
if str(SRC_PATH) not in sys.path:
    sys.path.append(str(SRC_PATH))


from engine import diagnose_case


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="NetSage AI",
    page_icon="🌐",
    layout="wide"
)
# =========================================================
# CUSTOM UI STYLE
# =========================================================

st.markdown(
    """
    <style>

    /* =====================================================
       GENERAL
       ===================================================== */

    .stApp {
        background-color: var(--background-color);
    }


    /* =====================================================
       MAIN TITLE
       ===================================================== */

    .main-title {
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 0;
        color: var(--text-color);
    }

    .subtitle {
        font-size: 17px;
        color: var(--text-color);
        opacity: 0.65;
        margin-top: 4px;
        margin-bottom: 20px;
    }


    /* =====================================================
       SECTION HEADINGS
       ===================================================== */

    h1, h2, h3 {
        color: var(--text-color);
    }


    /* =====================================================
       METRIC CARDS
       ===================================================== */

    [data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }


    /* =====================================================
       INFORMATION CARDS
       ===================================================== */

    .info-card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .label {
        font-size: 13px;
        font-weight: 600;
        color: var(--text-color);
        opacity: 0.65;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .value {
        font-size: 16px;
        color: var(--text-color);
        margin-top: 5px;
    }


    /* =====================================================
       ROOT CAUSE CARD
       ===================================================== */

    .root-cause {
        background-color: var(--secondary-background-color);
        border-left: 5px solid #2563eb;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 15px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }


    /* =====================================================
       DEMO MODE BADGE
       ===================================================== */

    .demo-badge {
        display: inline-block;
        background-color: rgba(234, 88, 12, 0.12);
        color: #ea580c;
        border: 1px solid rgba(234, 88, 12, 0.35);
        border-radius: 20px;
        padding: 5px 12px;
        font-size: 13px;
        font-weight: 600;
    }


    /* =====================================================
       FOOTER
       ===================================================== */

    .footer {
        text-align: center;
        color: var(--text-color);
        opacity: 0.65;
        font-size: 13px;
        padding: 15px;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


df = load_data()


# =========================================================
# AUDIT LOG FUNCTION
# =========================================================

def save_audit_log(
    case_id,
    decision,
    diagnosis,
    edited_fix=None,
    review_note=""
):

    DOCS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # Create audit file if it does not exist
    if not AUDIT_LOG_PATH.exists():

        with open(
            AUDIT_LOG_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(
                "# NetSage AI - Model Audit Log\n\n"
            )

            file.write(
                "This log records human review decisions "
                "for AI-generated network diagnoses.\n\n"
            )

            file.write(
                "---\n\n"
            )

    # Build audit record
    lines = []

    lines.append("## Review Record")
    lines.append("")
    lines.append(
        f"**Timestamp:** {timestamp}"
    )
    lines.append("")
    lines.append(
        f"**Case ID:** {case_id}"
    )
    lines.append("")
    lines.append(
        f"**Human Decision:** {decision}"
    )
    lines.append("")
    lines.append(
        f"**AI Root Cause:** {diagnosis['root_cause']}"
    )
    lines.append("")
    lines.append(
        f"**AI Confidence:** {diagnosis['confidence']}"
    )
    lines.append("")
    lines.append(
        f"**AI OSI Layer:** {diagnosis['osi_layer']}"
    )
    lines.append("")

    # Evidence
    lines.append("### AI Evidence")
    lines.append("")

    for evidence in diagnosis["evidence"]:
        lines.append(
            f"- {evidence}"
        )

    lines.append("")

    # Next command
    lines.append(
        "### AI Recommended Next Command"
    )
    lines.append("")
    lines.append("```text")
    lines.append(
        diagnosis["next_command"]
    )
    lines.append("```")
    lines.append("")

    # Fix steps
    lines.append(
        "### AI Proposed Fix"
    )
    lines.append("")

    for step in diagnosis["fix_steps"]:
        lines.append(
            f"- {step}"
        )

    lines.append("")

    # Edit information
    if decision == "Edit":

        lines.append(
            "### Human Edited Fix"
        )
        lines.append("")
        lines.append("```text")
        lines.append(
            edited_fix or ""
        )
        lines.append("```")
        lines.append("")

    # Review note
    if review_note:

        lines.append(
            f"**Reviewer Note:** {review_note}"
        )
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("")

    # Save
    with open(
        AUDIT_LOG_PATH,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            "\n".join(lines)
        )


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🌐 NetSage AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent Network Troubleshooting & Diagnostic Platform'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<span class="demo-badge">● DEMO / HUMAN-IN-THE-LOOP</span>',
    unsafe_allow_html=True
)

st.write(
    "AI-assisted troubleshooting for Cisco-style "
    "Packet Tracer and networking lab environments."
)

st.divider()


# =========================================================
# DASHBOARD SUMMARY
# =========================================================

st.header("📊 Diagnostic Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Cases",
        len(df)
    )

with col2:
    st.metric(
        "Concepts",
        df["concept_tag"].nunique()
    )

with col3:
    st.metric(
        "High Severity",
        len(
            df[df["severity"] == "High"]
        )
    )

with col4:
    st.metric(
        "OSI Layers",
        df["osi_layer"].nunique()
    )


st.divider()


# =========================================================
# CASE SELECTION
# =========================================================

st.header("🔍 Network Troubleshooting")

case_ids = df["case_id"].tolist()

selected_case_id = st.selectbox(
    "Select Troubleshooting Case",
    case_ids
)


# ---------------------------------------------------------
# Clear old diagnosis when case changes
# ---------------------------------------------------------

previous_case = st.session_state.get(
    "selected_case"
)

if (
    previous_case is not None
    and previous_case != selected_case_id
):

    st.session_state.pop(
        "diagnosis",
        None
    )

    st.session_state.pop(
        "review_submitted",
        None
    )


st.session_state[
    "selected_case"
] = selected_case_id


# Get selected case
selected_row = df[
    df["case_id"] == selected_case_id
].iloc[0]

case = selected_row.to_dict()


# =========================================================
# CASE INFORMATION
# =========================================================

st.subheader("📋 Case Information")

info1, info2, info3 = st.columns(3)

with info1:
    st.markdown(
        f"""
        <div class="info-card">
            <div class="label">Case ID</div>
            <div class="value">{case["case_id"]}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with info2:
    st.markdown(
        f"""
        <div class="info-card">
            <div class="label">Concept</div>
            <div class="value">{case["concept_tag"]}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with info3:
    st.markdown(
        f"""
        <div class="info-card">
            <div class="label">OSI Layer</div>
            <div class="value">{case["osi_layer"]}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown(
    f"""
    <div class="info-card">
        <div class="label">Problem</div>
        <div class="value">{case["symptom"]}</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    f"""
    <div class="info-card">
        <div class="label">Topology</div>
        <div class="value">{case["topology_note"]}</div>
    </div>
    """,
    unsafe_allow_html=True
)

if case["severity"] == "High":
    st.error(f"🔴 Severity: {case['severity']}")
elif case["severity"] == "Medium":
    st.warning(f"🟠 Severity: {case['severity']}")
else:
    st.info(f"🟢 Severity: {case['severity']}")


# =========================================================
# SHOW COMMAND EVIDENCE
# =========================================================

st.subheader(
    "📟 Show-Command Evidence"
)

st.code(
    case["show_outputs"],
    language="text"
)


# =========================================================
# RUN DIAGNOSIS
# =========================================================

st.divider()

if st.button(
    "🔎 Run NetSage AI Diagnosis",
    type="primary",
    use_container_width=True
):

    with st.spinner(
        "Analyzing network case..."
    ):

        result = diagnose_case(
            case
        )

    st.session_state[
        "diagnosis"
    ] = result

    st.session_state[
        "review_submitted"
    ] = False

    st.rerun()


# =========================================================
# DIAGNOSIS
# =========================================================

if "diagnosis" in st.session_state:

    result = st.session_state[
        "diagnosis"
    ]

    diagnosis = result[
        "diagnosis"
    ]

    st.divider()

    st.header(
        "🤖 NetSage AI Diagnosis"
    )


    # -----------------------------------------------------
    # Diagnosis Summary
    # -----------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Confidence",
            diagnosis["confidence"]
        )

    with col2:
        st.metric(
            "OSI Layer",
            diagnosis["osi_layer"]
        )

    with col3:
        st.metric(
            "Checker Status",
            result["checker"]["status"]
        )

    with col4:
        st.metric(
            "Source",
            result["source"]
        )


    # -----------------------------------------------------
    # Root Cause
    # -----------------------------------------------------

    st.markdown(
    f"""
    <div class="root-cause">
        <div class="label">Detected Root Cause</div>
        <div class="value">
            {diagnosis["root_cause"]}
        </div>
    </div>
    """,
    unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # Evidence
    # -----------------------------------------------------

    st.subheader(
        "📌 Evidence"
    )

    for evidence in diagnosis["evidence"]:

        st.write(
            f"• {evidence}"
        )


    # -----------------------------------------------------
    # Next Command
    # -----------------------------------------------------

    st.subheader(
        "💻 Recommended Next Command"
    )

    st.code(
        diagnosis["next_command"],
        language="text"
    )


    # -----------------------------------------------------
    # Proposed Fix
    # -----------------------------------------------------

    st.subheader(
        "🛠️ Proposed Fix"
    )

    for number, step in enumerate(
        diagnosis["fix_steps"],
        start=1
    ):

        st.write(
            f"{number}. {step}"
        )


    # =====================================================
    # HUMAN REVIEW
    # =====================================================

    st.divider()

    st.header(
        "👤 Human Review"
    )

    st.warning(
        "AI recommendations must be reviewed "
        "by a human before acceptance."
    )


    decision = st.radio(
        "Review Decision",
        [
            "Accept",
            "Edit",
            "Reject"
        ],
        horizontal=True
    )


    # -----------------------------------------------------
    # EDIT
    # -----------------------------------------------------

    edited_fix = ""

    if decision == "Edit":

        st.subheader(
            "✏️ Edit Proposed Fix"
        )

        edited_fix = st.text_area(
            "Modify the fix steps",
            value="\n".join(
                diagnosis["fix_steps"]
            ),
            height=150
        )


    # -----------------------------------------------------
    # REJECT
    # -----------------------------------------------------

    reject_reason = ""

    if decision == "Reject":

        reject_reason = st.text_area(
            "Reason for rejection",
            placeholder=(
                "Explain why the AI diagnosis "
                "is incorrect or insufficient."
            ),
            height=120
        )


    # -----------------------------------------------------
    # REVIEW NOTE
    # -----------------------------------------------------

    reviewer_note = st.text_area(
        "Reviewer Note (optional)",
        placeholder=(
            "Add any additional observation "
            "about this review."
        ),
        height=100
    )


    # -----------------------------------------------------
    # SUBMIT REVIEW
    # -----------------------------------------------------

    if st.button(
        "Submit Human Review",
        type="primary",
        use_container_width=True
    ):

        case_id = result[
            "case_id"
        ]


        # ---------------------------------------------
        # ACCEPT
        # ---------------------------------------------

        if decision == "Accept":

            save_audit_log(
                case_id=case_id,
                decision="Accept",
                diagnosis=diagnosis,
                review_note=reviewer_note
            )

            st.session_state[
                "review_submitted"
            ] = True

            st.success(
                f"Case {case_id} accepted "
                "and recorded in the audit log."
            )


        # ---------------------------------------------
        # EDIT
        # ---------------------------------------------

        elif decision == "Edit":

            if not edited_fix.strip():

                st.error(
                    "Please provide the edited fix "
                    "before submitting."
                )

            else:

                save_audit_log(
                    case_id=case_id,
                    decision="Edit",
                    diagnosis=diagnosis,
                    edited_fix=edited_fix,
                    review_note=reviewer_note
                )

                st.session_state[
                    "review_submitted"
                ] = True

                st.success(
                    f"Case {case_id} edited "
                    "and recorded in the audit log."
                )

                st.subheader(
                    "Updated Human-Reviewed Fix"
                )

                st.code(
                    edited_fix,
                    language="text"
                )


        # ---------------------------------------------
        # REJECT
        # ---------------------------------------------

        elif decision == "Reject":

            if not reject_reason.strip():

                st.error(
                    "Please provide a reason "
                    "for rejecting the diagnosis."
                )

            else:

                combined_note = (
                    f"Rejection reason: "
                    f"{reject_reason}"
                )

                if reviewer_note:

                    combined_note += (
                        f"\nReviewer note: "
                        f"{reviewer_note}"
                    )

                save_audit_log(
                    case_id=case_id,
                    decision="Reject",
                    diagnosis=diagnosis,
                    review_note=combined_note
                )

                st.session_state[
                    "review_submitted"
                ] = True

                st.warning(
                    f"Case {case_id} rejected "
                    "and recorded in the audit log."
                )


# =========================================================
# FOOTER
# =========================================================

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="footer">
        🌐 <b>NetSage AI</b><br>
        Human-in-the-Loop Network Troubleshooting Platform<br>
        Deterministic Checker • AI Diagnosis • Human Review • Audit Logging
    </div>
    """,
    unsafe_allow_html=True
)
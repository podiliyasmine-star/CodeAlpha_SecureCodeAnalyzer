
import streamlit as st
import subprocess
import tempfile
import json
import sys
import os

def get_recommendation(test_id):
    recommendations = {
        "B105": (
            "Avoid hardcoding passwords. "
            "Use environment variables or a secure secrets manager."
        ),
        "B307": (
            "Avoid using eval(). "
            "Use ast.literal_eval() when you only need to parse Python literals."
        ),
    }

    return recommendations.get(
        test_id,
        "Review this security issue and follow secure coding practices."
    )

st.set_page_config(
    page_title="SecureCode Analyzer",
    page_icon="🔐",
    layout="wide"
)

# Light lavender theme
st.markdown("""
<style>
.stApp {
    background-color: #F8F7FF !important;
    color: #29264D !important;
}

.stApp p,
.stApp label,
.stApp span,
.stApp div {
    color: #454263;
}

h1, h2, h3 {
    color: #393466 !important;
}

/* Dashboard metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E5E0F5;
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricValue"] {
    color: #393466 !important;
}

/* File uploader */
section[data-testid="stFileUploader"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCD5F0;
    border-radius: 14px;
    padding: 15px;
}

section[data-testid="stFileUploader"] * {
    color: #393466 !important;
}

section[data-testid="stFileUploader"] button {
    background-color: #E9E3FF !important;
    border: 1px solid #C9BDF0 !important;
}

/* Scan button */
.stButton button {
    background-color: #7566B5 !important;
    color: white !important;
    border-radius: 10px;
    border: none;
}
/* Improve uploader visibility */
div[data-testid="stFileUploader"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCD5F0 !important;
    border-radius: 14px !important;
    padding: 18px !important;
}

div[data-testid="stFileUploader"] section {
    background-color: #FFFFFF !important;
}

div[data-testid="stFileUploader"] small {
    color: #454263 !important;
}

div[data-testid="stFileUploader"] button {
    background-color: #E9E3FF !important;
    color: #393466 !important;
    border: 1px solid #C9BDF0 !important;
}

/* Security finding expandable headers */
div[data-testid="stExpander"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCD5F0 !important;
    border-radius: 12px !important;
    overflow: hidden;
}

div[data-testid="stExpander"] summary {
    background-color: #EAE5FA !important;
    color: #393466 !important;
}

div[data-testid="stExpander"] summary span,
div[data-testid="stExpander"] summary p,
div[data-testid="stExpander"] summary svg {
    color: #393466 !important;
    fill: #393466 !important;
}

div[data-testid="stExpander"] > div {
    background-color: #FFFFFF !important;
    color: #393466 !important;
}

/* Fix success and information messages */
div[data-testid="stAlert"] {
    background-color: #EAE5FA !important;
    border: 1px solid #D5C9F0 !important;
    border-radius: 12px !important;
}

/* Make all alert text readable */
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] svg {
    color: #393466 !important;
    fill: #393466 !important;
}

/* Keep alert text clearly visible */
div[data-testid="stAlert"] {
    color: #393466 !important;
}
/* Make alert panels readable */
div[data-testid="stAlert"] {
    background-color: #EAF2FF !important;
    border: 1px solid #C5D8F5 !important;
    color: #263451 !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] strong,
div[data-testid="stAlert"] span {
    color: #263451 !important;
}

/* Make expander headings readable */
div[data-testid="stExpander"] summary {
    background-color: #EDE9FE !important;
    color: #29234D !important;
}

div[data-testid="stExpander"] summary span,
div[data-testid="stExpander"] summary p {
    color: #29234D !important;
}
</style>
""", unsafe_allow_html=True)

st.title("🔐 SecureCode Analyzer")
st.subheader("Python Security Auditing Dashboard")
st.write("Analyze Python code and identify potential security weaknesses.")

# Session state
if "findings" not in st.session_state:
    st.session_state.findings = []
if "scanned" not in st.session_state:
    st.session_state.scanned = False

# Dashboard metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Files Scanned", 1 if st.session_state.scanned else 0)

with col2:
    st.metric("Issues Found", len(st.session_state.findings))

with col3:
    status = "Scanned" if st.session_state.scanned else "Not Scanned"
    st.metric("Security Status", status)

st.divider()

# Code scanner
st.header("📂 Code Scanner")

uploaded_file = st.file_uploader(
    "Upload a Python file",
    type=["py"]
)

if uploaded_file is not None:

    st.markdown(
    f"""
    <div style="
        background-color: #E8F1FF;
        color: #24324A;
        border: 1px solid #B8D0F5;
        padding: 16px;
        border-radius: 10px;
        margin: 10px 0;
    ">
        📄 Selected file: {uploaded_file.name}
    </div>
    """,
    unsafe_allow_html=True
)

    if st.button("🔍 Scan Code", type="primary"):

        temp_path = None

        try:
            # Save upload temporarily
            with tempfile.NamedTemporaryFile(
                mode="wb",
                suffix=".py",
                delete=False
            ) as temp_file:
                temp_file.write(uploaded_file.getvalue())
                temp_path = temp_file.name

            # Run Bandit security scan
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "bandit",
                    "-f",
                    "json",
                    "-q",
                    temp_path
                ],
                capture_output=True,
                text=True,
                timeout=30
            )

            if not result.stdout.strip():
                st.error("Bandit did not return a scan report.")
                st.code(result.stderr)
            else:
                report = json.loads(result.stdout)

                st.session_state.findings = report.get(
                    "results", []
                )
                st.session_state.scanned = True

                st.markdown(
    """
    <div style="
        background-color: #E6F7EF;
        color: #20543B;
        border: 1px solid #A8DFC2;
        padding: 16px;
        border-radius: 10px;
        margin: 10px 0;
    ">
        ✓ Security scan completed!
    </div>
    """,
    unsafe_allow_html=True
)
        except subprocess.TimeoutExpired:
            st.error("Scan timed out. Try a smaller file.")

        except json.JSONDecodeError:
            st.error("Could not read the Bandit scan report.")

        except Exception as error:
            st.error(f"Scan failed: {error}")

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

# Display findings
if st.session_state.scanned:

    findings = st.session_state.findings

    st.divider()
    st.header("📊 Security Scan Results")

    if not findings:
        st.success("No issues were reported by Bandit.")
    else:
        high = sum(
            item["issue_severity"] == "HIGH"
            for item in findings
        )
        medium = sum(
            item["issue_severity"] == "MEDIUM"
            for item in findings
        )
        low = sum(
            item["issue_severity"] == "LOW"
            for item in findings
        )

        a, b, c = st.columns(3)
        a.metric("High", high)
        b.metric("Medium", medium)
        c.metric("Low", low)

        for index, item in enumerate(findings, 1):
            severity = item.get("issue_severity", "UNKNOWN")

            with st.expander(
                f"{index}. {severity} - {item.get('test_name', 'Security issue')}"
            ):
                st.write("**Description:**", item.get("issue_text"))
                st.write("**Line:**", item.get("line_number"))
                st.write("**Test ID:**", item.get("test_id"))
                st.write("**Confidence:**", item.get("issue_confidence"))
                st.subheader("💡 Security Recommendation")
                recommendation = get_recommendation(
                    item.get("test_id")
                )
                st.write(recommendation)
                st.markdown(
                    """
                    <div style="
                        background-color: #E8F1FF;
                        color: #24324A;
                        border: 1px solid #B8D0F5;
                        padding: 16px;
                        border-radius: 10px;
                        margin-top: 12px;
                        font-weight: 500;
                    ">
                        Review this finding and apply an appropriate
                        security fix before using the code.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        report = "SECURECODE ANALYZER - SECURITY REPORT\n"
        report += "=" * 45 + "\n\n"
        report += f"Total issues found: {len(findings)}\n\n"

        for index, item in enumerate(findings, 1):
            report += f"Issue {index}\n"
            report += f"Severity: {item.get('issue_severity')}\n"
            report += f"Description: {item.get('issue_text')}\n"
            report += f"Line: {item.get('line_number')}\n"
            report += f"Test ID: {item.get('test_id')}\n"
            report += f"Confidence: {item.get('issue_confidence')}\n"
            report += "-" * 45 + "\n"

        st.download_button(
        label="📥 Download Security Report",
        data=report,
        file_name="SecureCode_Security_Report.txt",
        mime="text/plain"
        )
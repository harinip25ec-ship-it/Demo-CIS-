
import json
from pathlib import Path
from datetime import datetime, timezone
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

BASE = Path(__file__).parent
RULES_FILE = BASE / "data" / "cis_style_rules.json"
CONFIG_FILE = BASE / "data" / "sample_config.json"
DB_FILE = BASE / "data" / "scan_history.db"

st.set_page_config(page_title="AI CIS Compliance Checker", page_icon="🛡️", layout="wide")

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scanned_at TEXT NOT NULL,
            passed INTEGER NOT NULL,
            failed INTEGER NOT NULL,
            unknown INTEGER NOT NULL,
            score REAL NOT NULL
        )""")

def evaluate(config, rules):
    results = []
    for rule in rules:
        key = rule["config_key"]
        actual = config.get(key)
        expected = rule["expected"]
        if key not in config or actual is None:
            status = "Unknown"
        elif actual == expected:
            status = "Pass"
        else:
            status = "Fail"
        results.append({
            "rule_id": rule["rule_id"],
            "title": rule["title"],
            "category": rule["category"],
            "severity": rule["severity"],
            "status": status,
            "expected": str(expected),
            "actual": "Not provided" if actual is None else str(actual),
            "explanation": rule["explanation"],
            "remediation": rule["remediation"],
            "source_note": rule["source_note"]
        })
    return results

def save_scan(results):
    counts = pd.Series([r["status"] for r in results]).value_counts().to_dict()
    passed = counts.get("Pass", 0)
    failed = counts.get("Fail", 0)
    unknown = counts.get("Unknown", 0)
    score = round(100 * passed / max(1, passed + failed + unknown), 1)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("INSERT INTO scans(scanned_at, passed, failed, unknown, score) VALUES(?,?,?,?,?)",
                     (stamp, passed, failed, unknown, score))
    return passed, failed, unknown, score, stamp

init_db()
st.title("🛡️ AI-Powered Continuous CIS Security Compliance Checker")
st.caption("Educational prototype • Read-only sample-data assessment • No system settings are changed")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Open page", ["Dashboard", "Security Findings", "Configuration", "Scan History", "About"])
    st.divider()
    st.info("This starter version evaluates a sample JSON snapshot. It does not scan or modify your operating system.")

rules = load_json(RULES_FILE)
default_config = load_json(CONFIG_FILE)

if "config" not in st.session_state:
    st.session_state.config = default_config.copy()

if page == "Configuration":
    st.subheader("Configuration snapshot")
    st.write("Edit the demonstration values to simulate a system configuration. Values are checked locally.")
    edited = {}
    for key, value in st.session_state.config.items():
        if isinstance(value, bool):
            edited[key] = st.toggle(key.replace("_", " ").title(), value=value)
        else:
            edited[key] = st.text_input(key.replace("_", " ").title(), value=str(value))
    if st.button("Save demonstration configuration", type="primary"):
        st.session_state.config = edited
        st.success("Demo configuration updated.")
    st.download_button("Download configuration JSON",
        data=json.dumps(st.session_state.config, indent=2),
        file_name="configuration_snapshot.json", mime="application/json")

results = evaluate(st.session_state.config, rules)
passed, failed, unknown = [sum(r["status"] == s for r in results) for s in ["Pass", "Fail", "Unknown"]]
score = round(100 * passed / max(1, len(results)), 1)

if page == "Dashboard":
    st.subheader("Compliance overview")
    if st.button("Run compliance scan", type="primary"):
        passed, failed, unknown, score, stamp = save_scan(results)
        st.success(f"Scan completed at {stamp}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Compliance score", f"{score}%")
    c2.metric("Passed", passed)
    c3.metric("Failed", failed)
    c4.metric("Unknown", unknown)
    chart_df = pd.DataFrame({"Status": ["Pass", "Fail", "Unknown"], "Count": [passed, failed, unknown]})
    st.plotly_chart(px.pie(chart_df, names="Status", values="Count", hole=.48,
                           title="Assessment result distribution"), use_container_width=True)
    st.caption("Score is calculated as passed checks divided by all checks. Unknown checks are not treated as compliant.")
    st.subheader("Latest assessment")
    st.dataframe(pd.DataFrame(results)[["rule_id", "title", "severity", "status"]], use_container_width=True, hide_index=True)

elif page == "Security Findings":
    st.subheader("Security findings and AI-style guidance")
    st.write("The explanation text below is generated from the local rule catalogue. Connect a vetted AI service later if required.")
    for r in results:
        with st.expander(f'{r["rule_id"]} — {r["title"]} [{r["status"]}]'):
            st.write(f'**Severity:** {r["severity"]}  |  **Category:** {r["category"]}')
            st.write(f'**Observed value:** `{r["actual"]}`')
            st.write(f'**Expected value:** `{r["expected"]}`')
            st.write("**Why it matters**")
            st.write(r["explanation"])
            st.write("**Suggested remediation**")
            st.write(r["remediation"])
            st.caption(r["source_note"])

elif page == "Scan History":
    st.subheader("Scan history")
    with sqlite3.connect(DB_FILE) as conn:
        history = pd.read_sql_query("SELECT scanned_at, passed, failed, unknown, score FROM scans ORDER BY id DESC", conn)
    if history.empty:
        st.info("No saved scans yet. Go to Dashboard and select Run compliance scan.")
    else:
        st.dataframe(history, use_container_width=True, hide_index=True)
        st.line_chart(history.sort_values("scanned_at").set_index("scanned_at")["score"])

elif page == "About":
    st.subheader("About this prototype")
    st.markdown("""
**Purpose:** Demonstrate a continuous compliance workflow using a local configuration snapshot and a small, illustrative rule catalogue.

**Current capabilities**
- Compare configuration values against expected values.
- Classify checks as Pass, Fail, or Unknown.
- Show risk explanations and remediation guidance.
- Calculate a simple compliance score.
- Save scan history in SQLite.
- Export the configuration snapshot.

**Not included yet**
- Official CIS Benchmark certification or full benchmark coverage.
- Production authentication or multi-user access.
- Privileged endpoint agents or automatic remediation.
- Live background scheduling or external AI API calls.

**Safety:** This prototype is read-only and uses sample data. Review all suggested changes with an administrator before applying them.
""")

# Export current assessment from every page
csv_data = pd.DataFrame(results).to_csv(index=False)
st.sidebar.download_button("Download findings CSV", csv_data, "compliance_findings.csv", "text/csv")

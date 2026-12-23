# AI-Powered Continuous CIS Security Compliance Checker

An educational prototype that evaluates a sample system-configuration snapshot against an illustrative CIS-style rule catalogue.

## Features
- Pass / Fail / Unknown compliance checks
- Compliance score and dashboard chart
- Rule-based explanations and remediation guidance
- Editable demonstration configuration
- SQLite scan history
- CSV findings export

## Requirements
- Python 3.10+
- pip

## Run locally
```bash
python -m venv .venv
```

Windows:
```powershell
.venv\Scripts\activate
```

macOS / Linux:
```bash
source .venv/bin/activate
```

Install and start:
```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser. Select **Configuration** to change sample values and **Dashboard** to run a scan.

## Important scope note
This project currently uses sample data and illustrative CIS-style checks. It is not a certified CIS assessment tool and does not establish compliance with an official CIS Benchmark. For a real assessment, select the exact operating system and benchmark version, then validate each rule against the applicable official CIS Benchmark and licensing terms.

The prototype does not change system settings or perform privileged system scans.

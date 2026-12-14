# CodeAlpha_SecureCodeAnalyzer

A Python-based security auditing dashboard that analyzes Python source code using Bandit and provides security recommendations.

## Features
- Upload Python files for security analysis.
- Detect common security vulnerabilities.
- Classify findings by severity.
- Display vulnerability descriptions, line numbers and confidence levels.
- Provide security recommendations.
- Download security scan reports.

## Technologies Used
- Python
- Streamlit
- Bandit

## Installation

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
python -m streamlit run app.py
```

## Testing

The project includes:
- `sample_test.py` – tests vulnerability detection.
- `clean_test.py` – tests code without reported issues.

## Project Purpose

SecureCode Analyzer helps users identify potential security weaknesses in Python code and understand recommended improvements.

## Disclaimer

This tool provides automated static analysis and does not replace a complete professional security review.

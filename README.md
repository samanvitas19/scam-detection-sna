# ScamShield — AI-Based Phishing & Scam Detection

A Social Network Analysis mini-project combining the team's trained message classifier with network intelligence about known domains and phone numbers.

## Features
- ML scam probability using the saved TF-IDF vectorizer and classifier.
- Network lookup for known domain and phone-number hubs.
- Tested score-fusion rule and High / Medium / Low risk verdict.
- Matched hub details and the project's network graph.
- Streamlit interface with a methodology sidebar.

## Project structure
The original teammate files remain in their existing locations. `network_api.py` and `graph_builder.py` are at the repository root; do not move them without updating imports.

## Setup (Windows PowerShell)
Python 3.13 is recommended.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If activation is blocked in PowerShell:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run
From the repository root:
```powershell
streamlit run app/app.py
```
Open the local URL Streamlit prints (normally http://localhost:8501).

## Detection logic
For a newly pasted message, the app calls `predict_score(text)` and `get_domain_risk(text)`. It does not call `get_cluster_risk(message_id)` because a new pasted message is not already in the dataset.

```python
p = predict_score(text)
r = get_domain_risk(text)["risk"]
score = p if r is None else (p + r) / 2
label = "High" if score >= 0.7 else "Medium" if score >= 0.5 else "Low"
```

- High: score >= 0.70
- Medium: 0.50 <= score < 0.70
- Low: score < 0.50

A missing network match means the classifier score is used alone; it does not mean the message is safe. Network lookup recognizes only indicators represented in the existing network reference data.

## Notes
- The saved classifier was checked with scikit-learn 1.8.0; the dependency is pinned to that version.
- Do not retrain or replace the saved classifier as part of running the app.
- Risk scores are estimates, not definitive proof.

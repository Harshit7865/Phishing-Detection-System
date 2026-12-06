# Phishing Website Detection System (Machine Learning)

A green-themed Streamlit web app that analyses a URL **as text only** and estimates whether it looks
legitimate or potentially phishing. Built for education and defensive cybersecurity.

> This is an automated screening tool, not a guaranteed security verdict. It can produce false
> positives and false negatives. Never open suspicious links to "test" them.

## Features
- URL input with validation (empty, spaces, wrong scheme, incomplete domain)
- 16 URL features: length, dots, hyphens, digits, special characters, subdomains, IP address, HTTPS, `@`, URL shorteners, suspicious words and more
- Logistic Regression vs Random Forest comparison, best model chosen on a validation set
- Result dashboard: prediction, risk category (Low / Medium / High), model probability, extracted features, warning flags
- Prediction history with statistics and a clear-history option (query strings are never stored)
- Model Information page with metrics, confusion matrix, dataset details and limitations

## Project structure
| File | Purpose |
|---|---|
| `app.py` | Streamlit web app (4 pages) |
| `feature_extraction.py` | Converts a URL into numeric features and validates input |
| `prepare_dataset.py` | Downloads the dataset and creates `dataset.csv` |
| `train_model.py` | Cleans data, trains and evaluates models, saves `model.pkl` and `metrics.json` |
| `tests/test_feature_extraction.py` | Tests with legitimate, suspicious, invalid and edge-case URLs |
| `.streamlit/config.toml` | Green theme settings |
| `requirements.txt` | Python libraries needed |

`dataset.csv`, `model.pkl`, `metrics.json` and `history.csv` are generated on your machine.

## Setup (Windows)
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python prepare_dataset.py
python train_model.py
streamlit run app.py
```
If the download in `prepare_dataset.py` fails, download the CSV manually from the UCI page below, save it as
`data/PhiUSIIL_Phishing_URL_Dataset.csv`, and run the script again.

Run the tests: `python tests/test_feature_extraction.py`

## Dataset
**PhiUSIIL Phishing URL Dataset** by Arvind Prasad and Shalini Chandra (2024), UCI Machine Learning Repository,
licence CC BY 4.0. It has 134,850 legitimate and 100,945 phishing URLs. Original label 1 = legitimate,
0 = phishing; this project flips it so `is_phishing = 1` means phishing.
Source: https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
Paper: https://doi.org/10.1016/j.cose.2023.103545

## ML workflow
Load -> explore -> clean (missing values, duplicates) -> extract features -> split (80/20, stratified) ->
train two models -> compare on a validation set -> evaluate once on the test set -> save with Joblib.
Duplicates are removed before splitting and the scaler is fitted inside a pipeline, to avoid data leakage.

## Evaluation
Run `python train_model.py` to get your real accuracy, precision, recall, F1 and confusion matrix. They are shown
in the app and saved in `metrics.json`. Add your own numbers here after training.

## Limitations
- URL text only: no page content, domain age or blocklists
- Dataset is a snapshot (around 2023) and attackers change tactics
- Dataset collection patterns can make scores look better than real-world performance
- HTTPS does not prove a site is safe

## Screenshots
Add screenshots of Home, URL Analysis, History and Model Information in a `screenshots/` folder and link them here.

## Security note
Never commit passwords, API keys or private data.

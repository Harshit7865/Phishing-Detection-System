"""
app.py
------
Streamlit web app (green theme). Run:  streamlit run app.py
Pages: Home | URL Analysis | History | Model Information
"""
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import joblib
import pandas as pd
import streamlit as st

from feature_extraction import (FEATURE_LABELS, FEATURE_NAMES, extract_features,
                                get_warning_flags, normalize_url, validate_url)

MODEL_PATH = Path("model.pkl")
METRICS_PATH = Path("metrics.json")
HISTORY_PATH = Path("history.csv")
ASSETS = Path("assets")
HISTORY_COLUMNS = ["time", "url", "prediction", "phishing_probability", "risk"]

st.set_page_config(page_title="Phishing URL Detector", page_icon="🛡️", layout="wide")

# ---------- Green theme CSS ----------
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] { background: #0F3D2E; }
    [data-testid="stSidebar"] * { color: #E6F4EA !important; }
    .banner { background: linear-gradient(120deg, #0F3D2E 0%, #1B8A4B 100%);
              padding: 1.6rem 2rem; border-radius: 14px; color: #fff; margin-bottom: 1.2rem; }
    .banner h1 { color: #fff; margin: 0; font-size: 2rem; }
    .banner p { color: #D5EEDD; margin: .4rem 0 0 0; }
    .card { background: #fff; border: 1px solid #BFDDC6; border-radius: 12px; padding: 1rem 1.2rem; }
    .result-ok { background: #E3F5E8; border-left: 8px solid #1B8A4B; padding: 1rem 1.2rem; border-radius: 10px; }
    .result-bad { background: #FBE7E4; border-left: 8px solid #C0392B; padding: 1rem 1.2rem; border-radius: 10px; }
    .result-ok h3, .result-bad h3 { margin: 0 0 .2rem 0; }
    div.stButton > button { background: #1B8A4B; color: #fff; border: 0; border-radius: 8px; padding: .5rem 1.4rem; }
    div.stButton > button:hover { background: #0F6B38; color: #fff; }
    </style>
    """,
    unsafe_allow_html=True,
)


def banner(title, subtitle):
    st.markdown(f'<div class="banner"><h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


# ---------- Loaders ----------
@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


@st.cache_data
def load_metrics():
    return json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else None


# ---------- History helpers ----------
def load_history() -> pd.DataFrame:
    if HISTORY_PATH.exists():
        return pd.read_csv(HISTORY_PATH)
    return pd.DataFrame(columns=HISTORY_COLUMNS)


def privacy_safe_url(url: str) -> str:
    """Query string aur fragment hata do (usme tokens / personal data ho sakta hai)."""
    p = urlparse(normalize_url(url))
    return f"{p.scheme}://{p.netloc}{p.path}"


def save_history(row: dict):
    hist = load_history()
    hist = pd.concat([hist, pd.DataFrame([row])], ignore_index=True)
    hist.to_csv(HISTORY_PATH, index=False)


def risk_category(prob: float) -> str:
    if prob < 0.30:
        return "Low"
    if prob < 0.70:
        return "Medium"
    return "High"


def analyse(url: str):
    model = load_model()
    feats = extract_features(url)
    X = pd.DataFrame([feats], columns=FEATURE_NAMES)
    prob = float(model.predict_proba(X)[0][1])  # phishing probability
    return {
        "url": url,
        "feats": feats,
        "prob": prob,
        "label": "Potential Phishing" if prob >= 0.5 else "Legitimate",
        "risk": risk_category(prob),
    }


# ---------- Navigation ----------
PAGES = ["Home", "URL Analysis", "History", "Model Information"]
if "page" not in st.session_state:
    st.session_state["page"] = "Home"

st.sidebar.markdown("## 🛡️ Phishing URL Detector")
st.sidebar.radio("Go to", PAGES, key="page")
st.sidebar.caption("Educational, defensive tool. Never open suspicious links to 'test' them.")

model = load_model()
if model is None:
    st.error(
        "Trained model not found. In the project folder, run `python prepare_dataset.py` "
        "and then `python train_model.py`, then restart the app."
    )
    st.stop()


def go_to_analysis():
    st.session_state["pending_url"] = st.session_state.get("home_url", "")
    st.session_state["page"] = "URL Analysis"
    st.session_state["auto_run"] = True


page = st.session_state["page"]

# ================= HOME =================
if page == "Home":
    banner("Phishing Website Detection System",
           "Check whether a URL looks legitimate or potentially phishing, using machine learning.")
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("How it works")
        st.markdown(
            "1. You enter a website URL.\n"
            "2. The app reads the URL **as text only** (it never opens the website).\n"
            "3. It extracts features such as length, dots, hyphens, IP address, HTTPS, subdomains.\n"
            "4. A trained machine learning model estimates the chance that the URL is phishing.\n"
            "5. You see the result, risk level, and the features behind it."
        )
        st.text_input("Enter a URL", key="home_url", placeholder="https://example.com/login")
        st.button("Analyse", on_click=go_to_analysis)
    with c2:
        st.markdown(
            '<div class="card"><b>Please remember</b><br>This is an automated screening '
            "tool, not a guaranteed security verdict. It can produce false positives "
            "(safe sites flagged) and false negatives (phishing missed). HTTPS alone does "
            "not prove a site is safe. Do not enter URLs containing passwords or tokens.</div>",
            unsafe_allow_html=True,
        )

# ================= URL ANALYSIS =================
elif page == "URL Analysis":
    banner("URL Analysis", "Paste a URL and get a prediction with the features behind it.")
    url_in = st.text_input("Website URL", value=st.session_state.get("pending_url", ""),
                           placeholder="https://example.com")
    run = st.button("Analyse") or st.session_state.pop("auto_run", False)

    if run:
        ok, msg = validate_url(url_in)
        if not ok:
            st.warning(msg)
        else:
            result = analyse(normalize_url(url_in))
            st.session_state["last_result"] = result
            save_history({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "url": privacy_safe_url(url_in),
                "prediction": result["label"],
                "phishing_probability": round(result["prob"], 4),
                "risk": result["risk"],
            })

    res = st.session_state.get("last_result")
    if res:
        is_bad = res["label"] != "Legitimate"
        css = "result-bad" if is_bad else "result-ok"
        icon = "⚠️" if is_bad else "✅"
        st.markdown(
            f'<div class="{css}"><h3>{icon} {res["label"]}</h3>'
            f'Risk category: <b>{res["risk"]}</b></div>',
            unsafe_allow_html=True,
        )
        st.write("")
        m1, m2, m3 = st.columns(3)
        m1.metric("Phishing probability (model estimate)", f"{res['prob']:.1%}")
        m2.metric("Legitimate probability", f"{1 - res['prob']:.1%}")
        m3.metric("Risk category", res["risk"])
        st.progress(min(max(res["prob"], 0.0), 1.0))
        st.caption("Analysed URL (text only, never opened): " + res["url"])

        flags = get_warning_flags(res["feats"])
        if flags:
            st.markdown("**Things worth noticing**")
            for f in flags:
                st.markdown(f"- {f}")

        st.markdown("**Extracted URL features**")
        table = pd.DataFrame(
            {"Feature": [FEATURE_LABELS[k] for k in FEATURE_NAMES],
             "Value": [res["feats"][k] for k in FEATURE_NAMES]})
        st.dataframe(table, hide_index=True, width="stretch")

        st.warning(
            "This is an automated screening tool, not a guaranteed security verdict. "
            "If you are unsure about a link, do not open it. Go to the official website "
            "by typing its address yourself."
        )

# ================= HISTORY =================
elif page == "History":
    banner("Prediction History", "URLs you analysed in this app (query strings are not stored).")
    hist = load_history()
    if hist.empty:
        st.info("No URLs analysed yet. Go to 'URL Analysis' to start.")
    else:
        total = len(hist)
        phish = int((hist["prediction"] == "Potential Phishing").sum())
        c1, c2, c3 = st.columns(3)
        c1.metric("Total URLs analysed", total)
        c2.metric("Legitimate predictions", total - phish)
        c3.metric("Phishing predictions", phish)
        st.bar_chart(hist["prediction"].value_counts(), color="#1B8A4B")
        st.dataframe(hist.iloc[::-1], hide_index=True, width="stretch")
        confirm = st.checkbox("I want to delete all history")
        if st.button("Clear history") and confirm:
            HISTORY_PATH.unlink(missing_ok=True)
            st.rerun()

# ================= MODEL INFORMATION =================
else:
    banner("Model Information", "Algorithm, evaluation results, dataset and limitations.")
    metrics = load_metrics()
    if metrics is None:
        st.info("metrics.json not found. Run `python train_model.py` to generate it.")
    else:
        st.subheader("Algorithm")
        st.write(f"Chosen model: **{metrics['chosen_model']}** "
                 "(picked by F1-score on a validation set taken from the training data; "
                 "Logistic Regression and Random Forest were both trained and compared).")

        st.subheader("Evaluation on the unseen test set")
        rows = []
        for name, r in metrics["test_results"].items():
            rows.append({"Model": name, "Accuracy": r["accuracy"], "Precision": r["precision"],
                         "Recall": r["recall"], "F1-score": r["f1"],
                         "False negatives": r["fn"], "False positives": r["fp"]})
        st.dataframe(pd.DataFrame(rows).style.format(
            {"Accuracy": "{:.4f}", "Precision": "{:.4f}", "Recall": "{:.4f}", "F1-score": "{:.4f}"}),
            hide_index=True, width="stretch")
        st.caption("Phishing is the positive class. A false negative means a phishing URL was "
                   "missed, which is the more dangerous mistake in security.")

        g1, g2 = st.columns(2)
        if (ASSETS / "confusion_matrix.png").exists():
            g1.image(str(ASSETS / "confusion_matrix.png"))
        if (ASSETS / "feature_importance.png").exists():
            g2.image(str(ASSETS / "feature_importance.png"))

        d = metrics["dataset"]
        st.subheader("Dataset")
        st.markdown(
            f"- Source: **{d['name']}** by Prasad & Chandra (2024), CC BY 4.0\n"
            f"- Rows after cleaning: **{d['rows_after_cleaning']:,}** "
            f"(removed {d['rows_removed']:,} duplicate/missing rows)\n"
            f"- Legitimate: **{d['legitimate']:,}**, Phishing: **{d['phishing']:,}**\n"
            f"- Training rows: {d['train_rows']:,}, test rows: {d['test_rows']:,}"
        )

    st.subheader("Limitations")
    st.markdown(
        "- Uses only the URL text. It does not check page content, domain age, or blocklists.\n"
        "- The dataset is a snapshot from around 2023, and attackers keep changing tactics.\n"
        "- Dataset collection can create patterns that make results look better than real-world use.\n"
        "- Legitimate sites can be flagged (false positives); phishing can be missed (false negatives).\n"
        "- HTTPS only means the connection is encrypted, not that the site is trustworthy.\n"
        "- Treat the output as one signal, never as a final verdict."
    )

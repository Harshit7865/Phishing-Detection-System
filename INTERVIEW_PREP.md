# Interview Preparation

## Short explanations
**1 minute:** I built a phishing URL detector in Python. The user enters a URL, the app extracts 16 text-based features such as length, hyphens, subdomains, IP address and suspicious words, and a trained machine learning model estimates the probability that it is phishing. I trained Logistic Regression and Random Forest on the public PhiUSIIL dataset, chose the better one on a validation set, and evaluated it on a separate test set using precision, recall and F1. The app is built with Streamlit, shows a risk category, and keeps a prediction history. It is a screening aid, not a guaranteed verdict.

**2 minutes:** (add) The dataset was cleaned for missing values and duplicates before splitting to avoid leakage. Phishing was treated as the positive class, so recall tells how many phishing URLs I caught, and a false negative is the costly error. I used class weights for imbalance, a scaler inside a pipeline so test data never influences training, and saved the model with Joblib. Limitations: only URL text, an older dataset, and possible dataset bias. Improvements: domain age, WHOIS, page content, blocklists, regular retraining.

## Core concepts
1. **Phishing**: tricking people into giving passwords, OTPs or money by pretending to be a trusted party.
2. **Phishing website**: a fake site that imitates a real one to steal information.
3. **URL feature extraction**: turning URL text into numbers a model can learn from.
4. **Why ML**: hand-written rules are easy to bypass; a model learns combinations of signals from data.
5. **Logistic Regression**: combines features into a probability between 0 and 1 using a weighted sum. Simple and explainable.
6. **Random Forest**: many decision trees vote. Handles non-linear patterns, usually stronger, less interpretable.
7. **Confusion matrix**: table of TP, TN, FP, FN. TP = phishing caught, TN = legit passed, FP = legit wrongly flagged, FN = phishing missed.
8. **Precision**: of URLs flagged phishing, how many really were. **Recall**: of real phishing URLs, how many we caught. **F1**: balance of both.
9. **Why recall matters**: one missed phishing link can cost someone their account, so false negatives are usually worse than false positives. The trade-off is user annoyance from false alarms.
10. **Limitations**: URL-only, dataset age and bias, attackers adapt, HTTPS is not proof of safety.
11. **Improvements**: WHOIS/domain age, page content, blocklist lookups, deep learning on URL characters, retraining, a threshold tuned for recall.

## Technical questions
- Why stratified split? Keeps class ratio equal in train and test.
- What is data leakage and how did you avoid it? Duplicate URLs removed before split; scaler fitted on training data only; model chosen on validation, not test.
- Why not rely on accuracy only? Accuracy can hide poor recall on the minority class.
- Why did you pick this model? Based on validation F1; say your actual result after running the training.
- How would you reduce false negatives? Lower the probability threshold, add features, retrain with fresh data.
- Why is HTTPS not a safe indicator? Attackers can get free HTTPS certificates too.

## HR questions
- Why this project? Phishing is a real, common threat and I wanted a practical cybersecurity and ML project.
- Biggest challenge? Understanding evaluation metrics and avoiding leakage.
- What did you learn? The full ML pipeline, feature engineering, deployment with Streamlit, and being honest about limitations.

## Resume description
Phishing Website Detection System | Python, Pandas, Scikit-learn, Streamlit
- Built a URL-based phishing classifier using 16 engineered features and compared Logistic Regression with Random Forest on the PhiUSIIL dataset (about 235k URLs).
- Evaluated with precision, recall, F1 and confusion matrix on a held-out test set; prevented leakage via deduplication and pipelines.
- Developed a Streamlit app with risk categories, feature explanations and prediction history.

## GitHub repository description
URL-based phishing website detection using machine learning (scikit-learn) with a green-themed Streamlit interface.

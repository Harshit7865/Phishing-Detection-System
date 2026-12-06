# Code ko simple Hinglish me samjho

## 1. feature_extraction.py (URL -> numbers)
ML model text nahi samajhta, sirf numbers. Isliye har URL se numbers nikalte hain.
Example: `http://secure-login.bank-verify.xyz/update` ->
- `url_length` = kitna lamba hai
- `num_hyphens` = 2 (hyphen zyada ho to shak badhta hai)
- `suspicious_word_count` = secure, login, verify, update jaise words
- `is_https` = 0 (HTTPS hona safe hone ka proof nahi hai, bas ek signal hai)
- `has_ip_address` = domain ki jagah `192.168.1.5` jaisa IP ho to 1

`validate_url()` pehle check karta hai ki input theek hai ya nahi (khali, spaces, galat format).
`normalize_url()` agar `http://` missing ho to laga deta hai.

## 2. prepare_dataset.py
UCI se dataset download karta hai. Sirf `url` aur `is_phishing` columns rakhta hai (1 = phishing, 0 = legitimate).

## 3. train_model.py (model sikhana)
- **Clean**: missing aur duplicate URLs hatao. Duplicate hatana zaroori hai, warna same URL train aur test dono me aa jaata hai (data leakage = exam me wahi sawal jo practice me padhe the).
- **Split**: 80% training, 20% testing. `stratify=y` matlab dono parts me phishing/legit ka ratio same.
- **Do models**: Logistic Regression (simple, seedha-saadha formula) aur Random Forest (bahut saare decision trees ka vote).
- **Validation**: training data ke andar se chhota hissa alag rakh kar best model chunte hain, taaki test set "unseen" rahe.
- **Metrics**: accuracy, precision, recall, F1, confusion matrix.
- **Save**: `joblib.dump` se trained model `model.pkl` me.

## 4. app.py (website)
- `st.sidebar.radio` se 4 pages.
- `analyse()` features nikalta hai, model se `predict_proba` leta hai (phishing ki probability).
- Probability 0.5 se upar = Potential Phishing. Risk: <30% Low, 30-70% Medium, 70%+ High.
- History `history.csv` me save hoti hai, par query string hata kar (usme personal tokens ho sakte hain).

"""
prepare_dataset.py
------------------
PhiUSIIL Phishing URL Dataset (UCI) download karke chhota, saaf dataset.csv banata hai.
Sirf 2 columns rakhte hain: url, is_phishing  (1 = phishing, 0 = legitimate)

Run:  python prepare_dataset.py

Agar internet download fail ho jaye to:
  1. https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset se CSV download karo
  2. File ko data/PhiUSIIL_Phishing_URL_Dataset.csv naam se save karo
  3. Dobara yeh script chalao
"""
from pathlib import Path

import pandas as pd

MANUAL_CSV = Path("data/PhiUSIIL_Phishing_URL_Dataset.csv")
OUTPUT = Path("dataset.csv")


def load_raw() -> pd.DataFrame:
    if MANUAL_CSV.exists():
        print(f"Reading local file: {MANUAL_CSV}")
        df = pd.read_csv(MANUAL_CSV, usecols=["URL", "label"])
        return df.rename(columns={"URL": "url", "label": "original_label"})

    print("Downloading dataset from UCI (needs internet, ~50 MB)...")
    from ucimlrepo import fetch_ucirepo

    data = fetch_ucirepo(id=967)
    df = pd.concat([data.data.features[["URL"]], data.data.targets], axis=1)
    df.columns = ["url", "original_label"]
    return df


def main():
    df = load_raw()
    # UCI me: 1 = legitimate, 0 = phishing. Hum ulta karte hain taaki 1 = phishing ho.
    df["is_phishing"] = (df["original_label"] == 0).astype(int)
    df = df[["url", "is_phishing"]]
    df.to_csv(OUTPUT, index=False)
    print(f"Saved {OUTPUT} with {len(df):,} rows.")
    print(df["is_phishing"].value_counts().rename({0: "legitimate", 1: "phishing"}))


if __name__ == "__main__":
    main()

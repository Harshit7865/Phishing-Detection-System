"""
feature_extraction.py
---------------------
URL ke text se numeric features nikalta hai (URL ko kabhi open nahi karta).
Model sirf numbers samajhta hai, isliye URL -> numbers me convert karte hain.
"""
import re
from urllib.parse import urlparse

import pandas as pd

# Common URL shortening services (short link ke peeche asli link chhup jaata hai)
SHORTENERS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly",
    "rebrand.ly", "cutt.ly", "shorturl.at", "tiny.cc", "rb.gy",
}

# Words jo phishing URLs me aksar aate hain (sirf hint, proof nahi)
SUSPICIOUS_WORDS = [
    "login", "signin", "verify", "update", "secure", "account", "bank",
    "confirm", "password", "wallet", "free", "bonus", "support", "billing",
]

IP_PATTERN = re.compile(r"^(\d{1,3}\.){3}\d{1,3}$")

# Model ko jis order me features milte hain (train aur app dono me same hona chahiye)
FEATURE_NAMES = [
    "url_length",
    "domain_length",
    "path_length",
    "num_dots",
    "num_hyphens",
    "num_underscores",
    "num_digits",
    "digit_ratio",
    "num_special_chars",
    "num_subdomains",
    "num_query_params",
    "has_ip_address",
    "is_https",
    "has_at_symbol",
    "is_shortener",
    "suspicious_word_count",
]

# App me dikhane ke liye simple naam
FEATURE_LABELS = {
    "url_length": "URL length",
    "domain_length": "Domain length",
    "path_length": "Path length",
    "num_dots": "Number of dots",
    "num_hyphens": "Number of hyphens",
    "num_underscores": "Number of underscores",
    "num_digits": "Number of digits",
    "digit_ratio": "Digit ratio",
    "num_special_chars": "Special characters",
    "num_subdomains": "Number of subdomains",
    "num_query_params": "Query parameters",
    "has_ip_address": "IP address as domain (1 = yes)",
    "is_https": "Uses HTTPS (1 = yes)",
    "has_at_symbol": "Contains @ symbol (1 = yes)",
    "is_shortener": "URL shortener (1 = yes)",
    "suspicious_word_count": "Suspicious words found",
}


def normalize_url(url: str) -> str:
    """Spaces hatao, aur agar http/https missing ho to http:// laga do."""
    url = str(url).strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def validate_url(raw: str):
    """
    User input check karta hai.
    Return: (is_valid: bool, message: str)
    """
    if raw is None or not str(raw).strip():
        return False, "Please enter a URL."
    raw = str(raw).strip()
    if len(raw) > 2000:
        return False, "URL is too long (maximum 2000 characters)."
    if re.search(r"\s", raw):
        return False, "URL should not contain spaces."
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", raw) and not raw.lower().startswith(("http://", "https://")):
        return False, "Only http:// and https:// URLs are supported."
    try:
        host = urlparse(normalize_url(raw)).hostname
    except ValueError:
        return False, "This does not look like a valid URL."
    if not host:
        return False, "Could not find a domain name in this URL."
    if not IP_PATTERN.match(host) and "." not in host:
        return False, "Domain looks incomplete (example: example.com)."
    return True, "OK"


def extract_features(url: str) -> dict:
    """Ek URL se saare features nikalo aur dictionary me return karo."""
    url = normalize_url(url)
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
    except ValueError:
        parsed = urlparse("http://invalid")
        host = ""

    path = parsed.path or ""
    query = parsed.query or ""

    # Subdomains: www ko ginti me nahi lete. a.b.example.com -> 2 subdomains
    parts = [p for p in host.split(".") if p]
    parts_wo_www = parts[1:] if parts and parts[0] == "www" else parts
    num_subdomains = max(len(parts_wo_www) - 2, 0)

    digits = sum(c.isdigit() for c in url)
    special = sum((not c.isalnum()) for c in url)
    lower_url = url.lower()

    feats = {
        "url_length": len(url),
        "domain_length": len(host),
        "path_length": len(path),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_underscores": url.count("_"),
        "num_digits": digits,
        "digit_ratio": round(digits / len(url), 4) if url else 0,
        "num_special_chars": special,
        "num_subdomains": num_subdomains,
        "num_query_params": len([q for q in query.split("&") if q]) if query else 0,
        "has_ip_address": int(bool(IP_PATTERN.match(host))),
        "is_https": int(parsed.scheme == "https"),
        "has_at_symbol": int("@" in url),
        "is_shortener": int(host in SHORTENERS or host.replace("www.", "", 1) in SHORTENERS),
        "suspicious_word_count": sum(lower_url.count(w) for w in SUSPICIOUS_WORDS),
    }
    return feats


def extract_features_df(urls) -> pd.DataFrame:
    """Bahut saare URLs ke features ek DataFrame me (training ke liye)."""
    rows = [extract_features(u) for u in urls]
    return pd.DataFrame(rows, columns=FEATURE_NAMES)


def get_warning_flags(feats: dict) -> list:
    """Simple human-readable red flags (explainability ke liye)."""
    flags = []
    if feats["has_ip_address"]:
        flags.append("Domain is a raw IP address instead of a name.")
    if feats["has_at_symbol"]:
        flags.append("URL contains '@', which can hide the real destination.")
    if feats["is_shortener"]:
        flags.append("URL shortener used, so the final destination is hidden.")
    if feats["num_subdomains"] >= 3:
        flags.append("Many subdomains (can imitate a trusted brand).")
    if feats["num_hyphens"] >= 4:
        flags.append("Many hyphens in the URL.")
    if feats["url_length"] > 100:
        flags.append("Very long URL.")
    if feats["suspicious_word_count"] >= 2:
        flags.append("Several words common in phishing (login, verify, secure ...).")
    if not feats["is_https"]:
        flags.append("Not using HTTPS (but HTTPS alone does NOT prove a site is safe).")
    return flags

"""
Simple tests (text analysis only, koi URL open nahi hota).
Run:  python -m pytest tests -v     (ya)     python tests/test_feature_extraction.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from feature_extraction import extract_features, normalize_url, validate_url


def test_legitimate_looking_url():
    f = extract_features("https://www.wikipedia.org")
    assert f["is_https"] == 1
    assert f["has_ip_address"] == 0
    assert f["num_subdomains"] == 0
    assert f["is_shortener"] == 0


def test_ip_address_url():
    f = extract_features("http://192.168.10.5/login")
    assert f["has_ip_address"] == 1
    assert f["is_https"] == 0


def test_suspicious_looking_url():
    f = extract_features("http://secure-login.verify-account.example-bank.com.test.xyz/update")
    assert f["num_hyphens"] >= 3
    assert f["num_subdomains"] >= 3
    assert f["suspicious_word_count"] >= 3


def test_shortener_and_at_symbol():
    assert extract_features("https://bit.ly/abc123")["is_shortener"] == 1
    assert extract_features("http://google.com@evil.example/x")["has_at_symbol"] == 1


def test_missing_scheme_is_handled():
    assert normalize_url("example.com").startswith("http://")
    assert extract_features("example.com")["is_https"] == 0


def test_invalid_inputs():
    for bad in ["", "   ", "hello world", "ftp://example.com", "http://", "localhost", "a" * 2500]:
        ok, _ = validate_url(bad)
        assert not ok, f"should be invalid: {bad!r}"


def test_valid_inputs():
    for good in ["https://example.com", "example.com/path?x=1", "http://10.0.0.1"]:
        ok, _ = validate_url(good)
        assert ok, f"should be valid: {good!r}"


def test_edge_cases_do_not_crash():
    for edge in ["http://[::1", "https://exa mple.com", "http://a.b", "https://" + "a." * 50 + "com"]:
        extract_features(edge)  # sirf crash nahi hona chahiye


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)

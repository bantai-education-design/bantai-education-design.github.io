"""Verify a published sitemap without modifying production."""
import hashlib
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from plan_safe_repairs import plan

URL = "https://bantai-education-design.github.io/sitemap.xml"
MAX_BYTES = 5_000_000

def classify(expected, actual):
    try:
        before = plan(expected.decode("utf-8"))
        after = plan(actual.decode("utf-8"))
    except (ValueError, UnicodeError, ET.ParseError):
        return "invalid_xml"
    if before["candidates"]:
        return "expected_not_repaired"
    if expected == actual:
        return "verified"
    if after["candidates"]:
        return "public_duplicates"
    return "different_version"

def fetch_public():
    request = urllib.request.Request(URL, headers={"User-Agent":"BanTai-maintenance-verifier","Cache-Control":"no-cache"})
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200 or response.geturl() != URL:
            raise ValueError("unexpected HTTP response or redirect")
        raw = response.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:
            raise ValueError("response exceeds limit")
        return raw

def main():
    expected=Path("sitemap.xml").read_bytes()
    try:
        actual=fetch_public()
        status=classify(expected,actual)
        result={"status":status,"expected_sha256":hashlib.sha256(expected).hexdigest(),"public_sha256":hashlib.sha256(actual).hexdigest()}
    except (OSError,ValueError) as exc:
        result={"status":"unavailable","reason":str(exc)}
    print(json.dumps(result,ensure_ascii=False))
    return 0 if result["status"]=="verified" else 1

if __name__=="__main__":
    sys.exit(main())

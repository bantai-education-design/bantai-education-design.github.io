"""Fail publication if the approved catalog artwork is absent or altered."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = "assets/images/books/sports-preview/"
EXPECTED = {
    "series-logo.png": "6334bfece5e59e6a9b49c9e42c80c0d3c1794223a125be25c4a05b0c973847fe",
    "vol-01.webp": "615f6bc9c396bf95cfacc184eed41d34d7f61b7de5360f73c34c9b0780b4b569",
    "vol-02.webp": "97051e4529331a93fc8a49113bcc691288be8034ae36c59d9f9cc930e239b543",
    "vol-03.webp": "270e4393de9ffa2cd29373ce94deac57a35c59f4fa440830d5bde9610ffe9811",
    "vol-04.webp": "3ba91193813fa3801c97ff7883196cc03d570ea71ecb99ac072d2e82889a4d1a",
    "vol-05.webp": "772da302853542238c13886b931f4b1a50ed60f05b30816753e4f13161a5e4b1",
    "vol-06.webp": "265302317a59a105e07ee0dffc502827fa895c365fb9c539759366b6a6e979cf"
}
NOTICE = "正式刊行時には、表紙・書名・副題・内容等が変更になる場合があります。"

def main():
    errors = []
    html = (ROOT / "books/index.html").read_text(encoding="utf-8")
    data = json.loads((ROOT / "data/product-details/books.json").read_text(encoding="utf-8"))
    source = json.dumps(data, ensure_ascii=False)
    for name, expected in EXPECTED.items():
        path = ROOT / BASE / name
        if not path.is_file():
            errors.append(f"Missing: {path.relative_to(ROOT)}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            errors.append(f"Artwork differs from approved v2 package: {name}")
        if "/" + BASE + name not in html or "/" + BASE + name not in source:
            errors.append(f"Missing HTML or JSON reference: {name}")
    if html.count('class="sports-preview-card"') != 6:
        errors.append("Expected exactly six preview cards")
    if NOTICE not in html or NOTICE not in source:
        errors.append("Publication change notice missing")
    if 'id="gymnastics-guide"' not in html or 'id="gymnastics-guide-samples"' not in html:
        errors.append("Existing gymnastics catalog content missing")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("PASS: seven approved assets, six preview cards, notice and existing gymnastics content.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

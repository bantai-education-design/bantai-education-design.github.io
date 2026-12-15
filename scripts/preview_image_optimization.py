"""Generate review-only WebP candidates; never overwrite source assets."""
from pathlib import Path
from PIL import Image, ImageOps, ImageChops, ImageStat
import hashlib
import base64
import json
import math

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "image-optimization-preview"
TARGETS = (
    ("assets/images/columns/national-assessment-cbt-2027-thumbnail-approved.webp", 300000),
    ("assets/images/columns/teacher-salary-shortage-20261018/thumbnail.jpg", 200000),
)
def main():
    OUT.mkdir(exist_ok=True)
    report = []
    for index, (rel, budget) in enumerate(TARGETS, 1):
        path = ROOT / rel
        original = path.read_bytes()
        with Image.open(path) as opened:
            source = ImageOps.exif_transpose(opened).convert("RGB")
        source_size = source.size
        # Preserve aspect ratio; compare encoding loss at equal dimensions.
        resized = source.copy()
        resized.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        candidates = []
        for q in (90, 85, 80):
            dest = OUT / f"{index}-q{q}.webp"
            resized.save(dest, "WEBP", quality=q, method=6)
            with Image.open(dest) as decoded:
                diff = ImageChops.difference(resized, decoded.convert("RGB"))
                mse = sum(value ** 2 for value in ImageStat.Stat(diff).rms) / 3
            psnr = round(10 * math.log10(255**2 / mse), 2) if mse else None
            candidates.append({"file":dest.name,"quality":q,"bytes":dest.stat().st_size,
                               "psnr_db":psnr,"within_budget":dest.stat().st_size <= budget})
        resized.save(OUT / f"{index}-reference.png")
        assert path.read_bytes() == original
        report.append({"source":rel,"sha256":hashlib.sha256(original).hexdigest(),
                       "original_bytes":len(original),"original_size":source_size,
                       "candidate_size":resized.size,"budget":budget,"candidates":candidates})
    result = json.dumps(report, ensure_ascii=False, indent=2)
    (OUT / "report.json").write_text(result, encoding="utf-8")
    print(result)
    # Temporary transport of public image candidates via read-only CI logs.
    for name in ('1-q90.webp', '2-q90.webp'):
        data = (OUT / name).read_bytes()
        encoded = base64.b64encode(data).decode('ascii')
        print(f'IMAGE_SHA256 {name} {hashlib.sha256(data).hexdigest()}')
        for offset in range(0, len(encoded), 4096):
            print(f'IMAGE_CHUNK {name} {offset:08d} {encoded[offset:offset+4096]}')

if __name__ == "__main__":
    main()

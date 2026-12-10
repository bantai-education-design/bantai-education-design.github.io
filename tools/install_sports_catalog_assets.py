"""Install exactly the approved v2 catalog artwork from a local ZIP."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import hashlib
from check_sports_catalog_assets import ROOT, BASE, EXPECTED, main as check

def install(archive):
    with ZipFile(archive) as z:
        artwork = {name: z.read(BASE + name) for name in EXPECTED}
    for name, data in artwork.items():
        if hashlib.sha256(data).hexdigest() != EXPECTED[name]:
            raise ValueError(f"Unapproved artwork: {name}")
    target = ROOT / BASE
    for name, data in artwork.items():
        path = target / name
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(f"Refusing to overwrite differing artwork: {path}")
    target.mkdir(parents=True, exist_ok=True)
    for name, data in artwork.items():
        path = target / name
        if not path.exists():
            path.write_bytes(data)
    return check()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    raise SystemExit(install(args.archive))

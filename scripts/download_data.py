"""Download the PhiUSIIL Phishing URL dataset (UCI #967, CC BY 4.0) and verify it.

Usage: python scripts/download_data.py
Output: data/raw/phiusiil.zip and data/raw/extracted/PhiUSIIL_Phishing_URL_Dataset.csv
"""
import hashlib
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"
SHA256 = "0a639fd03aea6308c5b1c10c92aa23c2ce1505447a9137271865cd0badc9a59a"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    zpath = RAW / "phiusiil.zip"
    if not zpath.exists():
        print("Downloading", URL)
        urllib.request.urlretrieve(URL, zpath)
    digest = hashlib.sha256(zpath.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"Checksum mismatch: {digest} != {SHA256}")
    out = RAW / "extracted"
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(zpath) as zf:
        for name in zf.namelist():
            # refuse paths that would escape the target directory
            if Path(name).is_absolute() or ".." in Path(name).parts:
                raise SystemExit(f"Unsafe path in archive: {name}")
        zf.extractall(out)
    print("OK:", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()

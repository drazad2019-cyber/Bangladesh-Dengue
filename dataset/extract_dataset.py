"""Reassemble, verify and extract the synthetic dengue research package."""

import hashlib
from pathlib import Path
from zipfile import ZipFile


def main():
    dataset_dir = Path(__file__).resolve().parent
    parts_dir = dataset_dir / "archive-parts"
    archive_name = "Bangladesh_Dengue_Synthetic_Research_Package.zip"
    expected_sha256 = "e901e731d947f787c4f1b0277723d250784a540a587e56a64ea8535cac656bcf"
    parts = [parts_dir / f"package.zip.part{number:02d}" for number in range(1, 9)]
    archive_bytes = b"".join(part.read_bytes() for part in parts)
    if hashlib.sha256(archive_bytes).hexdigest() != expected_sha256:
        raise SystemExit("Dataset archive checksum mismatch. Check that all eight parts are intact.")
    archive = dataset_dir / archive_name
    archive.write_bytes(archive_bytes)
    with ZipFile(archive) as package:
        package.extractall(dataset_dir)
    print(dataset_dir / "SYNTHETIC_Bangladesh_Dengue_100000.csv")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Download ChEMBL RDF complete dump.

ChEMBL provides its full database as RDF (Turtle format) via the EBI FTP server.
The RDF dump contains all compounds, assays, activities, targets, and mechanisms.

Current size: ~15 GB compressed for the full release.
Source: https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBL-RDF/
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

import requests
from tqdm import tqdm

BASE_URL = "https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBL-RDF"
CHUNK_SIZE = 8 * 1024 * 1024  # 8MB


def get_latest_version():
    """Find the latest ChEMBL version from the FTP index."""
    print("Finding latest ChEMBL RDF release...")
    r = requests.get(BASE_URL + "/", timeout=30)
    r.raise_for_status()
    versions = sorted(
        set(re.findall(r'([\d.]+)/', r.text)),
        key=lambda value: tuple(map(int, value.split("."))),
        reverse=True,
    )
    for v in versions:
        if re.match(r'^\d+\.\d+$', v):
            print(f"Latest version: {v}")
            return v
    raise ValueError("Could not determine latest ChEMBL version")


def list_release_files(version):
    """List all RDF files for a given ChEMBL version."""
    url = f"{BASE_URL}/{version}/"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    files = re.findall(r'(chembl_[\w.-]+\.ttl\.gz)', r.text)
    return sorted(set(files))


def get_file_size(url):
    r = requests.head(url, timeout=30, allow_redirects=True)
    r.raise_for_status()
    return int(r.headers.get("content-length", 0))


def download_file(url, dest: Path, expected_size: int = 0):
    dest.parent.mkdir(parents=True, exist_ok=True)
    existing = dest.stat().st_size if dest.exists() else 0

    if existing and existing == expected_size:
        print(f"  Already complete: {dest.name}")
        return

    headers = {}
    mode = "wb"
    if existing and expected_size and existing < expected_size:
        print(f"  Resuming from {existing:,} bytes: {dest.name}")
        headers["Range"] = f"bytes={existing}-"
        mode = "ab"

    r = requests.get(url, headers=headers, stream=True, timeout=60)
    r.raise_for_status()

    total = expected_size or int(r.headers.get("content-length", 0))
    bar = tqdm(
        total=total,
        initial=existing,
        unit="B",
        unit_scale=True,
        unit_divisor=1024,
        desc=dest.name,
    )
    with open(dest, mode) as f:
        for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))
    bar.close()


def main():
    download_dir = Path("download")
    download_dir.mkdir(exist_ok=True)

    version = get_latest_version()
    files = list_release_files(version)

    if not files:
        print("ERROR: No RDF files found", file=sys.stderr)
        sys.exit(1)

    print(f"ChEMBL {version}: {len(files)} RDF files to download")

    total_size = 0
    metadata = {
        "version": version,
        "files": [],
        "download_date": datetime.now().isoformat(),
    }

    for fname in files:
        url = f"{BASE_URL}/{version}/{fname}"
        dest = download_dir / fname
        print(f"\nDownloading {fname}...")
        try:
            size = get_file_size(url)
            total_size += size
            download_file(url, dest, size)
            metadata["files"].append({"name": fname, "url": url, "size_bytes": size})
        except Exception as e:
            print(f"  ERROR: {e}", file=sys.stderr)
            sys.exit(1)

    meta_path = download_dir / "metadata.json"
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nDownload complete: {len(files)} files, {total_size / 1e9:.1f} GB total")
    print(f"Metadata: {meta_path}")


if __name__ == "__main__":
    main()

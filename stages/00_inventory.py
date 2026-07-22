#!/usr/bin/env python3
"""Inventory the current upstream ChEMBL RDF release without downloading it."""

import argparse
import json
import re
from datetime import datetime, timezone
from urllib.request import Request, urlopen

BASE_URL = "https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBL-RDF"


def read(url: str) -> str:
    with urlopen(url, timeout=60) as response:
        return response.read().decode()


def size(url: str) -> int:
    with urlopen(Request(url, method="HEAD"), timeout=60) as response:
        return int(response.headers["Content-Length"])


def inventory() -> dict:
    versions = sorted(
        set(re.findall(r'href="([0-9]+\.[0-9]+)/?"', read(BASE_URL + "/"))),
        key=lambda value: tuple(map(int, value.split("."))),
        reverse=True,
    )
    if not versions:
        raise RuntimeError("no ChEMBL RDF releases found")
    release = versions[0]
    release_url = f"{BASE_URL}/{release}/"
    names = sorted(set(re.findall(r'href="(chembl_[^"/]+\.ttl\.gz)"', read(release_url))))
    files = [{"name": name, "bytes": size(release_url + name)} for name in names]
    return {
        "schema_version": "1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "release": release,
        "release_url": release_url,
        "files": files,
        "file_count": len(files),
        "compressed_bytes": sum(item["bytes"] for item in files),
        "scope": "upstream inventory only; no RDF content was downloaded or parsed",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output")
    args = parser.parse_args()
    rendered = json.dumps(inventory(), indent=2) + "\n"
    if args.output:
        with open(args.output, "w") as stream:
            stream.write(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()

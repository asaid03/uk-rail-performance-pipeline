"""Read the exact ORR response bytes recorded in a portfolio snapshot."""

import gzip
import hashlib
import json

from src.data_processing.ingest import PPM_URL, PUNCTUALITY_URL, SOURCE_URL


def read_bundle(directory):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    responses = []
    for url in (SOURCE_URL, PUNCTUALITY_URL, PPM_URL):
        table = url.rsplit("/", 1)[1]
        entry = manifest[table]
        payload = gzip.decompress((directory / f"{table}.json.gz").read_bytes())
        if entry["url"] != url or hashlib.sha256(payload).hexdigest() != entry["sha256"]:
            raise ValueError(f"Snapshot source or checksum mismatch for {table}")
        responses.append(payload)
    return responses

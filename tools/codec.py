"""Encrypt/decrypt the personal manuscript dataset without printing its key.

Requires cryptography. Example:
python tools/codec.py seal records.json data.enc.json --key-file /private/key.txt
"""
import argparse
import base64
import json
import os
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

AAD = b"binghong-paper-tracker-v1"
ACTIVE = {"under_review", "with_editor", "submitted", "revision_submitted",
          "review_complete", "decision_pending", "revision_requested"}

def b64(value):
    return base64.urlsafe_b64encode(value).decode().rstrip("=")

def unb64(value):
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))

def normalize(value):
    import re
    return re.sub(r"R\d+$", "", str(value).strip().upper())

def validate(data):
    assert data.get("schemaVersion") == 1 and data.get("revision")
    records = data["records"]
    assert isinstance(records, list) and len(records) <= 300
    assert len({r["id"] for r in records}) == len(records)
    excluded = {normalize(r["manuscript"]) for r in data.get("excluded", [])}
    for record in records:
        assert record["status"] in ACTIVE, "Only active submissions may be shown"
        assert record["journal"] and record["title"] and record["confirmedAt"]
        assert record["trackingUrl"].startswith("https://")
        assert not record.get("manuscript") or normalize(record["manuscript"]) not in excluded

def seal(data, key):
    validate(data)
    iv = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(iv, json.dumps(data, ensure_ascii=False).encode(), AAD)
    return {"version": 1, "algorithm": "AES-GCM", "iv": b64(iv), "ciphertext": b64(ciphertext)}

def open_envelope(envelope, key):
    assert envelope["version"] == 1 and envelope["algorithm"] == "AES-GCM"
    data = json.loads(AESGCM(key).decrypt(unb64(envelope["iv"]), unb64(envelope["ciphertext"]), AAD))
    validate(data)
    return data

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["seal", "open"])
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--key-file", required=True, type=Path)
    args = parser.parse_args()
    key = unb64(args.key_file.read_text().strip())
    assert len(key) == 32
    value = json.loads(args.input.read_text())
    output = seal(value, key) if args.action == "seal" else open_envelope(value, key)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2))
    if args.action == "open":
        args.output.chmod(0o600)
    print(f"{args.action}: validated output written")

if __name__ == "__main__":
    main()

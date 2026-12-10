"""Check a study's pinned codelist version against a local sign-off record."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys


SKILL_SCRIPTS = Path(__file__).resolve().parents[1] / "skills/clin-nav/scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from bounded_json import read_strict_json


MAX_BYTES = 256 * 1024


class LockError(ValueError):
    """A validation error with a fixed diagnostic safe to print."""


def _object(value: object, keys: set[str], error: str) -> dict:
    if not isinstance(value, dict) or value.keys() != keys:
        raise LockError(error)
    return value


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def _matches(pattern: str, value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _validate_content(value: object) -> dict:
    error = "invalid codelist version content"
    content = _object(value, {"source_vocabulary", "source_code", "sites"}, error)
    sites = content["sites"]
    if (
        not _text(content["source_vocabulary"]) or not _text(content["source_code"])
        or not isinstance(sites, dict) or not sites
    ):
        raise LockError(error)
    for site, value in sites.items():
        mapping = _object(value, {"vocabulary_version", "include"}, error)
        codes = mapping["include"]
        if (
            not _text(site) or not _text(mapping["vocabulary_version"])
            or not isinstance(codes, list) or not all(_text(code) for code in codes)
            or len(codes) != len(set(codes))
        ):
            raise LockError(error)
    return content


def _validate_signoff(value: object) -> dict:
    if value is None:
        raise LockError("selected version has no recorded sign-off")
    error = "invalid codelist sign-off record"
    signoff = _object(value, {"reviewer", "signed_on", "sha256"}, error)
    signed_on = signoff["signed_on"]
    if (
        not _text(signoff["reviewer"])
        or not _matches(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", signed_on)
        or not _matches(r"[a-f0-9]{64}", signoff["sha256"])
    ):
        raise LockError(error)
    try:
        date.fromisoformat(signed_on)
    except ValueError:
        raise LockError(error) from None
    return signoff


def validate_lock(manifest_data: object, pin_data: object) -> None:
    """Verify one explicitly pinned version without selecting or changing it."""
    error = "invalid codelist manifest"
    manifest = _object(manifest_data, {"schema_version", "codelist_id", "versions"}, error)
    pin = _object(pin_data, {"codelist_id", "version", "sha256"}, "invalid study pin")
    codelist_id = manifest["codelist_id"]
    versions = manifest["versions"]
    if manifest["schema_version"] != "1" or not _text(codelist_id) or not isinstance(versions, dict):
        raise LockError(error)
    if pin["codelist_id"] != codelist_id:
        raise LockError("study pin does not identify this codelist")
    version = pin["version"]
    if not _matches(r"v[1-9][0-9]*", version):
        raise LockError("study pin must use an explicit version")
    if not _matches(r"[a-f0-9]{64}", pin["sha256"]):
        raise LockError("invalid study pin digest")
    if version not in versions:
        raise LockError("pinned codelist version is missing")
    selected = _object(versions[version], {"content", "signoff"}, "invalid codelist version")
    signoff = _validate_signoff(selected["signoff"])
    content = _validate_content(selected["content"])
    serialized = json.dumps(
        {"codelist_id": codelist_id, "version": version, "content": content},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
    )
    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
    if digest != signoff["sha256"]:
        raise LockError("codelist content differs from the recorded sign-off")
    if digest != pin["sha256"]:
        raise LockError("codelist content differs from the study pin")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--study-pin", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = read_strict_json(args.manifest, max_bytes=MAX_BYTES)
        pin = read_strict_json(args.study_pin, max_bytes=MAX_BYTES)
        validate_lock(manifest, pin)
    except LockError as exc:
        parser.exit(2, f"{exc}\n")
    except (OSError, ValueError):
        parser.exit(2, "invalid or unreadable codelist inputs\n")
    print("codelist lock verified")


if __name__ == "__main__":
    main()

"""Exercise the repository-local codelist checker with fictional study inputs."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "evals/feasibility-consultation"
MANIFEST = CASE / "three-site-codelist-manifest.json"
STUDY_PIN = CASE / "three-site-study-codelist.json"


def check(manifest, study_pin):
    return subprocess.run(
        [
            sys.executable, "-B", str(ROOT / "scripts/check_codelist_lock.py"),
            "--manifest", str(manifest), "--study-pin", str(study_pin),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def content_digest(pin, content):
    canonical = json.dumps(
        {
            "codelist_id": pin["codelist_id"],
            "version": pin["version"],
            "content": content,
        },
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def test_previous_signed_version_remains_reproducible_with_draft_present():
    result = check(MANIFEST, STUDY_PIN)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "codelist lock verified"


def test_new_signed_version_can_be_pinned_without_replacing_previous_version(tmp_path):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    pin = json.loads(STUDY_PIN.read_text(encoding="utf-8"))
    pin["version"] = "v2"
    draft = manifest["versions"]["v2"]
    pin["sha256"] = content_digest(pin, draft["content"])
    draft["signoff"] = {
        "reviewer": "SYN-REQUESTER-1",
        "signed_on": "2026-12-10",
        "sha256": pin["sha256"],
    }
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    pin_path = tmp_path / "study-pin.json"
    pin_path.write_text(json.dumps(pin), encoding="utf-8")
    for reference in (STUDY_PIN, pin_path):
        result = check(manifest_path, reference)
        assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("scenario", "error"),
    [
        ("draft", "selected version has no recorded sign-off"),
        ("edited", "codelist content differs from the recorded sign-off"),
        ("latest", "study pin must use an explicit version"),
        ("changed-sign-off", "codelist content differs from the study pin"),
    ],
)
def test_codelist_lock_rejects_unapproved_or_unpinned_input(tmp_path, scenario, error):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    pin = json.loads(STUDY_PIN.read_text(encoding="utf-8"))
    if scenario == "draft":
        pin["version"] = "v2"
    if scenario in {"edited", "changed-sign-off"}:
        manifest["versions"]["v1"]["content"]["sites"]["B"]["include"].append("B-02")
    if scenario == "latest":
        pin["version"] = "latest"
    if scenario in {"draft", "changed-sign-off"}:
        selected = manifest["versions"][pin["version"]]
        digest = content_digest(pin, selected["content"])
        if scenario == "draft":
            pin["sha256"] = digest
        else:
            selected["signoff"]["sha256"] = digest

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    pin_path = tmp_path / "study-pin.json"
    pin_path.write_text(json.dumps(pin), encoding="utf-8")
    result = check(manifest_path, pin_path)
    assert result.returncode == 2, result.stderr
    assert result.stderr.strip() == error
    assert result.stdout == ""

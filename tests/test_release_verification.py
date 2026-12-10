from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

import scripts.verify_release as verify_release
from scripts.package_skill import build_package
from scripts.verify_release import (
    ReleaseVerificationError,
    verify_release_artifacts,
    verify_release_ref,
)


def _git(repo: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def _repository(
    tmp_path: Path, version: str = "0.2.2", name: str = "repo"
) -> Path:
    repo = tmp_path / name
    repo.mkdir(parents=True)
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Release Test")
    _git(repo, "config", "user.email", "release-test@example.invalid")
    (repo / "pyproject.toml").write_text(
        f'[project]\nname = "clin-data-nav"\nversion = "{version}"\n',
        encoding="utf-8",
    )
    _git(repo, "add", "pyproject.toml")
    _git(repo, "commit", "-m", "initial")
    return repo


def _run_verifier_cli(
    repo: Path,
    tag: str,
    *,
    main_ref: str = "main",
) -> subprocess.CompletedProcess:
    script = repo / "scripts/verify_release.py"
    script.parent.mkdir(exist_ok=True)
    source_script = (
        Path(__file__).resolve().parents[1] / "scripts/verify_release.py"
    )
    shutil.copy2(source_script, script)
    return subprocess.run(
        [
            sys.executable,
            str(script),
            "ref",
            "--tag",
            tag,
            "--main-ref",
            main_ref,
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )


def test_annotated_version_matched_main_reachable_tag_is_accepted(tmp_path):
    repo = _repository(tmp_path)
    _git(repo, "tag", "-a", "v0.2.2", "-m", "release v0.2.2")

    result = verify_release_ref(repo, "v0.2.2", "main")

    assert result.tag == "v0.2.2"
    assert result.version == "0.2.2"
    assert result.commit == _git(repo, "rev-parse", "HEAD")


def test_lightweight_tag_is_rejected(tmp_path):
    repo = _repository(tmp_path)
    _git(repo, "tag", "v0.2.2")

    with pytest.raises(ReleaseVerificationError, match="annotated"):
        verify_release_ref(repo, "v0.2.2", "main")


@pytest.mark.parametrize("tag", ["0.2.2", "v0.2", "v0.2.2-rc1", "-v0.2.2"])
def test_non_release_tag_shape_is_rejected(tmp_path, tag):
    repo = _repository(tmp_path)

    with pytest.raises(ReleaseVerificationError, match="vX.Y.Z"):
        verify_release_ref(repo, tag, "main")


def test_unicode_digit_in_release_tag_is_rejected(tmp_path):
    repo = _repository(tmp_path)

    with pytest.raises(ReleaseVerificationError, match="vX.Y.Z"):
        verify_release_ref(repo, "v1.1٢.3", "main")


def test_tag_and_project_version_mismatch_is_rejected(tmp_path):
    repo = _repository(tmp_path, version="0.2.1")
    _git(repo, "tag", "-a", "v0.2.2", "-m", "wrong version")

    with pytest.raises(ReleaseVerificationError, match="project version"):
        verify_release_ref(repo, "v0.2.2", "main")


def test_tag_must_match_checked_out_commit(tmp_path):
    repo = _repository(tmp_path)
    _git(repo, "tag", "-a", "v0.2.2", "-m", "release")
    (repo / "later.txt").write_text("later\n", encoding="utf-8")
    _git(repo, "add", "later.txt")
    _git(repo, "commit", "-m", "later")

    with pytest.raises(ReleaseVerificationError, match="checked-out HEAD"):
        verify_release_ref(repo, "v0.2.2", "main")


def test_tag_commit_must_be_reachable_from_main(tmp_path):
    repo = _repository(tmp_path)
    _git(repo, "switch", "-c", "release-side")
    (repo / "side.txt").write_text("side\n", encoding="utf-8")
    _git(repo, "add", "side.txt")
    _git(repo, "commit", "-m", "side")
    _git(repo, "tag", "-a", "v0.2.2", "-m", "side release")

    with pytest.raises(ReleaseVerificationError, match="reachable from main"):
        verify_release_ref(repo, "v0.2.2", "main")


def test_annotated_tag_that_does_not_peel_to_a_commit_is_rejected(tmp_path):
    repo = _repository(tmp_path)
    _git(repo, "tag", "-a", "v0.2.2", "HEAD^{tree}", "-m", "tree tag")

    with pytest.raises(ReleaseVerificationError, match="could not be completed safely"):
        verify_release_ref(repo, "v0.2.2", "main")


@pytest.mark.parametrize(
    "metadata",
    [None, "not valid toml = [", '[project]\nname = "clin-data-nav"\n'],
    ids=["missing", "malformed", "missing-version"],
)
def test_unreadable_project_metadata_is_rejected_safely(tmp_path, metadata):
    repo = _repository(tmp_path)
    _git(repo, "tag", "-a", "v0.2.2", "-m", "release")
    metadata_path = repo / "pyproject.toml"
    if metadata is None:
        metadata_path.unlink()
    else:
        metadata_path.write_text(metadata, encoding="utf-8")

    with pytest.raises(ReleaseVerificationError, match="could not be completed safely"):
        verify_release_ref(repo, "v0.2.2", "main")


def test_git_environment_cannot_redirect_verification_to_another_repository(
    tmp_path, monkeypatch
):
    repo = _repository(tmp_path, name="root")
    _git(repo, "tag", "-a", "v0.2.2", "-m", "release")
    root_commit = _git(repo, "rev-parse", "HEAD")
    other = _repository(tmp_path, name="other")
    _git(other, "tag", "v0.2.2")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))

    result = verify_release_ref(repo, "v0.2.2", "main")

    assert result.commit == root_commit


def test_cli_failure_is_safe_for_non_commit_tag_in_its_own_repository(tmp_path):
    repo = _repository(tmp_path)
    _git(repo, "tag", "-a", "v0.2.2", "HEAD^{tree}", "-m", "tree tag")

    result = _run_verifier_cli(repo, "v0.2.2")

    assert result.returncode == 1
    assert "release verification failed:" in result.stderr
    assert "Traceback" not in result.stderr


def test_cli_missing_tag_failure_is_safe_and_repository_local(tmp_path):
    repo = _repository(tmp_path)

    result = _run_verifier_cli(repo, "v0.2.2")

    assert result.returncode == 1
    assert "release tag does not exist: v0.2.2" in result.stderr
    assert "Traceback" not in result.stderr
    assert str(repo) not in result.stderr


def test_git_environment_filter_keeps_safe_directory_config_and_removes_redirects(
    tmp_path, monkeypatch
):
    captured = {}

    def run(*arguments, **kwargs):
        captured.update(kwargs["env"])
        return subprocess.CompletedProcess(arguments[0], 0, "", "")

    environment = {
        "GIT_DIR": "redirect",
        "GIT_WORK_TREE": "redirect",
        "GIT_OBJECT_DIRECTORY": "redirect",
        "GIT_NAMESPACE": "redirect",
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "safe.directory",
        "GIT_CONFIG_VALUE_0": "*",
    }
    # Restoring an empty variable can remove it from the Windows process environment.
    monkeypatch.setattr(verify_release, "os", SimpleNamespace(environ=environment))
    monkeypatch.setattr(verify_release.subprocess, "run", run)

    verify_release._git(tmp_path, "status")

    for name in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_NAMESPACE",
    ):
        assert name not in captured
    assert captured["GIT_CONFIG_COUNT"] == "1"
    assert captured["GIT_CONFIG_KEY_0"] == "safe.directory"
    assert captured["GIT_CONFIG_VALUE_0"] == "*"


def test_candidate_packager_output_passes_release_artifact_verification(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )

    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    assert package.archive.name == "clin-nav-0.11.5.zip"
    assert package.manifest.name == "clin-nav-0.11.5.manifest.json"
    assert manifest["version"] == "0.11.5"
    assert manifest["archive"] == package.archive.name
    verify_release_artifacts(package.archive, package.manifest)


def test_archive_sha_mismatch_is_rejected(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    package.archive.write_bytes(package.archive.read_bytes() + b"tamper")

    with pytest.raises(ReleaseVerificationError, match="archive SHA-256"):
        verify_release_artifacts(package.archive, package.manifest)


def test_unreadable_archive_is_rejected_safely(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    package.archive.unlink()

    with pytest.raises(ReleaseVerificationError, match="readable ZIP"):
        verify_release_artifacts(package.archive, package.manifest)


def test_unicode_digit_in_manifest_version_is_rejected(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    manifest["version"] = "1.1٢.3"
    package.manifest.write_text(
        json.dumps(manifest, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )

    with pytest.raises(ReleaseVerificationError, match="manifest version"):
        verify_release_artifacts(package.archive, package.manifest)


def test_member_hash_mismatch_is_rejected(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    manifest["files"][0]["sha256"] = "0" * 64
    package.manifest.write_text(
        json.dumps(manifest, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )

    with pytest.raises(ReleaseVerificationError, match="member SHA-256"):
        verify_release_artifacts(package.archive, package.manifest)


def test_boolean_manifest_member_size_is_rejected_as_invalid(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    manifest["files"][0]["size"] = True
    package.manifest.write_text(
        json.dumps(manifest, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )

    with pytest.raises(ReleaseVerificationError, match="member size is invalid"):
        verify_release_artifacts(package.archive, package.manifest)


def test_undeclared_archive_member_is_rejected(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    with ZipFile(package.archive, "a") as archive:
        archive.writestr("undeclared.txt", b"not in manifest")
    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    manifest["archive_sha256"] = hashlib.sha256(
        package.archive.read_bytes()
    ).hexdigest()
    package.manifest.write_text(
        json.dumps(manifest, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )

    with pytest.raises(ReleaseVerificationError, match="member set"):
        verify_release_artifacts(package.archive, package.manifest)


@pytest.mark.parametrize(
    "unsafe_path",
    [
        "../outside.txt",
        r"..\outside.txt",
        "./a",
        "a//b",
        "a/./b",
        "C:/a",
    ],
)
def test_unsafe_manifest_member_is_rejected(tmp_path, unsafe_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    manifest["files"][0]["path"] = unsafe_path
    package.manifest.write_text(
        json.dumps(manifest, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )

    with pytest.raises(ReleaseVerificationError, match="unsafe"):
        verify_release_artifacts(package.archive, package.manifest)


def test_artifact_resolve_failure_is_rejected_safely(tmp_path, monkeypatch):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )

    def fail_resolve(self, strict=False):
        raise OSError("fixture failure")

    monkeypatch.setattr(Path, "resolve", fail_resolve)

    with pytest.raises(ReleaseVerificationError, match="could not be completed safely"):
        verify_release_artifacts(package.archive, package.manifest)


def _refresh_archive_hash(package) -> None:
    manifest = json.loads(package.manifest.read_text(encoding="utf-8"))
    manifest["archive_sha256"] = hashlib.sha256(
        package.archive.read_bytes()
    ).hexdigest()
    package.manifest.write_text(
        json.dumps(manifest, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )


def _rewrite_zip_header_field(
    archive: Path,
    signature: bytes,
    offset: int,
    value: int,
) -> None:
    contents = bytearray(archive.read_bytes())
    start = 0
    while (index := contents.find(signature, start)) != -1:
        contents[index + offset : index + offset + 2] = value.to_bytes(2, "little")
        start = index + len(signature)
    archive.write_bytes(contents)


def test_unsupported_zip_compression_is_rejected_safely(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    _rewrite_zip_header_field(package.archive, b"PK\x01\x02", 10, 99)
    _refresh_archive_hash(package)

    with pytest.raises(ReleaseVerificationError, match="could not be completed safely"):
        verify_release_artifacts(package.archive, package.manifest)


def test_encrypted_zip_member_is_rejected_safely(tmp_path):
    package = build_package(
        Path("skills/clin-nav"),
        tmp_path / "dist",
    )
    _rewrite_zip_header_field(package.archive, b"PK\x01\x02", 8, 1)
    _refresh_archive_hash(package)

    with pytest.raises(ReleaseVerificationError, match="could not be completed safely"):
        verify_release_artifacts(package.archive, package.manifest)

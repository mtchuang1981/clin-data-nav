"""JSON-01..10. Check the two Ledger entry points without writing in the checkout."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/clin-nav"
RAW = (SKILL / "references/evidence-ledger-example.json").read_text(encoding="utf-8")
LIMIT = 262144


@pytest.mark.parametrize("script", [ROOT, SKILL])
@pytest.mark.parametrize("data,code", [
    (RAW.replace('"support_status":', '"support_status":"unsupported","support_status":').encode(), 2),
    (RAW.replace('"review_status":', '"review_status":"not-reviewed","review_status":').encode(), 2),
    (RAW.replace('"title":', '"title":"SYNTH_SECRET","title":').encode(), 2),
    (b'{"x":Infinity}', 2), (RAW.encode().ljust(LIMIT+1), 2),
    (b'['*13+b']'*13, 2), (RAW.encode().ljust(LIMIT), 0),
    (RAW.encode(), 0), (RAW.replace('direct-support','partial-support').encode(), 3),
    (b'SYNTH_SECRET\xff', 2)
], ids=[f"JSON-{n:02}" for n in range(1,11)])
def test_ledger(script, data, code, tmp_path):
    source = tmp_path / "synthetic.json"
    source.write_bytes(data)
    result = subprocess.run([sys.executable, "-B", str(script / "scripts/check_evidence_ledger.py"),
                             "--input", str(source), "--as-of", "2026-09-11"], capture_output=True)
    assert result.returncode == code
    assert b"SYNTH_SECRET" not in result.stdout + result.stderr
    if code == 2:
        assert not result.stdout and result.stderr.strip() == b"evidence ledger validation failed"
    else:
        assert json.loads(result.stdout)["status"] == ("complete" if not code else "review-required")

from pathlib import Path


def test_candidate_review_guide():
    text = Path("skills/clin-nav/references/feasibility-consultation.md").read_text("utf8")
    for phrase in ("Maps to value", "edge direction", "replacement", "cycle",
                   "evidence location", "do not automatically include",
                   "do not presume a dictionary error"):
        assert phrase in " ".join(text.split())


def test_reference_coverage():
    from scripts import vocabulary_qa as qa
    result = qa.run()
    assert result["counts"] == dict(exact=50, synonym=50, mapping=50,
                                    hierarchy=50, replacement=30, multiple=30,
                                    site=30, unknown=30)
    assert result["differences"] == []
    assert result["comparisons"] == 320


def test_hand_checked_controls():
    from scripts import vocabulary_qa as qa
    facts = qa.fixture()
    lookup = lambda op, key: qa.lookup(facts, op, key)
    assert lookup("site-A", "S0") == {"A0"}
    assert lookup("site-B", "S0") == {"B0", "B0-extra"}
    assert lookup("site-C", "S0") == set()
    assert lookup("maps", "B0-extra") == {"S0", "N0"}
    assert lookup("value", "B0-extra") == {"V0"}
    assert lookup("maps", "C0-old") == set()
    assert lookup("replacement", "C0-old") == {"C0-new"}
    assert lookup("desc", "P0") == {"S0", "N0", "D0"}
    assert lookup("anc", "D0") == {"P0", "S0", "N0"}
    assert lookup("desc", "D0") == set()
    assert lookup("synonym", "shared-0") == {"S0", "N0"}
    assert lookup("desc", "P9") == {"S9", "N9", "D9"}
    assert lookup("site-C", "S1") == {"C1"}
    assert lookup("replacement", "C2-old") == {"C2-new", "C2-alt"}


def test_wrong_group_fails_even_at_full_count(monkeypatch, capsys):
    from scripts import vocabulary_qa as qa
    cases = list(qa.probes())
    cases[0] = ("unknown", *cases[0][1:])
    monkeypatch.setattr(qa, "probes", lambda: iter(cases))
    assert qa.main() == 1
    assert '"coverage_complete": false' in capsys.readouterr().out


def test_detects_dropped_candidate(monkeypatch, capsys):
    from scripts import vocabulary_qa as qa
    original = qa.lookup

    def broken(facts, op, key):
        return original(facts, op, key) - {"B0-extra"}

    monkeypatch.setattr(qa, "lookup", broken)
    assert qa.main() == 1
    assert "B0-extra" in capsys.readouterr().out


def test_shared_fixture_loss_is_not_success(monkeypatch, capsys):
    from scripts import vocabulary_qa as qa
    facts = qa.fixture() - {("maps", "B8", "S8")}
    monkeypatch.setattr(qa, "fixture", lambda: facts)
    assert qa.main() == 1
    assert '"reference_matches": false' in capsys.readouterr().out


def test_substituted_probe_rejected(monkeypatch, capsys):
    from scripts import vocabulary_qa as qa
    cases = list(qa.probes())
    cases[0] = ("exact", "exact", "bogus")
    monkeypatch.setattr(qa, "probes", lambda: iter(cases))
    assert qa.main() == 1
    assert '"reference_matches": false' in capsys.readouterr().out

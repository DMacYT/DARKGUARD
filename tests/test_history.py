from pathlib import Path

from darkguard import history


def test_history_round_trip_and_newest_first(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(history, "ROOT", tmp_path)
    monkeypatch.setattr(history, "LOG", tmp_path / "events.jsonl")
    history.add_event({"type": "scan", "finding_count": 2})
    history.add_event({"type": "watcher_finding", "path": "sample.exe"})

    events = history.read_events()

    assert [event["type"] for event in events] == ["watcher_finding", "scan"]
    assert events[0]["path"] == "sample.exe"
    assert events[1]["finding_count"] == 2


def test_history_skips_corrupt_lines_and_respects_limit(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(history, "ROOT", tmp_path)
    monkeypatch.setattr(history, "LOG", tmp_path / "events.jsonl")
    history.LOG.write_text(
        '{"type":"one"}\\nnot-json\\n{"type":"two"}\\n{"type":"three"}\\n',
        encoding="utf-8",
    )

    events = history.read_events(limit=2)

    assert [event["type"] for event in events] == ["three", "two"]


def test_history_non_positive_limit_returns_empty(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(history, "LOG", tmp_path / "missing.jsonl")
    assert history.read_events(limit=0) == []

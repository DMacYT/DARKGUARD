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
        '{"type":"one"}\nnot-json\n{"type":"two"}\n{"type":"three"}\n',
        encoding="utf-8",
    )

    events = history.read_events(limit=2)

    assert [event["type"] for event in events] == ["three", "two"]


def test_history_non_positive_limit_returns_empty(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(history, "LOG", tmp_path / "missing.jsonl")
    assert history.read_events(limit=0) == []

def test_history_reads_only_bounded_tail(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(history, "LOG", tmp_path / "large.jsonl")
    records = [{"type": "event", "index": index, "payload": "x" * 120} for index in range(100)]
    history.LOG.write_text("".join(__import__("json").dumps(item) + chr(10) for item in records), encoding="utf-8")

    events = history.read_events(limit=5, max_bytes=800)

    assert len(events) <= 5
    assert events[0]["index"] == 99
    assert events[-1]["index"] >= 90

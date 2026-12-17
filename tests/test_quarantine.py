from pathlib import Path
import json

import pytest

from darkguard import quarantine


def test_quarantine_and_restore_round_trip(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    original = tmp_path / "sample.txt"
    original.write_text("safe test content", encoding="utf-8")

    item = quarantine.quarantine_file(original)
    assert not original.exists()
    assert Path(item["stored_path"]).exists()

    restored = quarantine.restore_file(item["id"])
    assert restored == original
    assert original.read_text(encoding="utf-8") == "safe test content"
    assert quarantine.list_items() == []


def test_restore_refuses_to_overwrite_existing_file(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    original = tmp_path / "sample.txt"
    original.write_text("first", encoding="utf-8")
    item = quarantine.quarantine_file(original)
    original.write_text("replacement", encoding="utf-8")

    with pytest.raises(FileExistsError):
        quarantine.restore_file(item["id"])
    assert original.read_text(encoding="utf-8") == "replacement"


def test_tampered_index_cannot_delete_file_outside_quarantine(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    outside = tmp_path / "important.txt"
    outside.write_text("keep me", encoding="utf-8")
    root.mkdir()
    (root / "index.json").write_text(json.dumps([{
        "id": "tampered", "stored_path": str(outside), "original_path": str(outside)
    }]), encoding="utf-8")

    with pytest.raises(ValueError):
        quarantine.delete_item("tampered")
    assert outside.read_text(encoding="utf-8") == "keep me"


def test_quarantine_refuses_file_changed_after_scan(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    original = tmp_path / "sample.txt"
    original.write_text("original contents", encoding="utf-8")
    expected = quarantine._sha256(original)
    original.write_text("changed contents", encoding="utf-8")

    with pytest.raises(ValueError, match="changed after scanning"):
        quarantine.quarantine_file(original, expected_sha256=expected)

    assert original.read_text(encoding="utf-8") == "changed contents"
    assert quarantine.list_items() == []


def test_quarantine_records_sha256(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    original = tmp_path / "sample.txt"
    original.write_text("integrity", encoding="utf-8")

    item = quarantine.quarantine_file(original)

    assert item["sha256"] == quarantine._sha256(Path(item["stored_path"]))

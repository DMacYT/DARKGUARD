from pathlib import Path

from darkguard.engine import EICAR_MARKER, inspect_file, sha256_file


def test_eicar_signature_is_detected(tmp_path: Path):
    sample = tmp_path / "eicar.com"
    sample.write_bytes(EICAR_MARKER)
    result = inspect_file(sample)
    assert result["status"] == "threat"
    assert "EICAR" in result["reason"]


def test_eicar_signature_is_detected_after_first_megabyte(tmp_path: Path):
    sample = tmp_path / "large-test.bin"
    sample.write_bytes(b"A" * (1024 * 1024 + 100) + EICAR_MARKER)
    assert inspect_file(sample)["status"] == "threat"


def test_eicar_signature_split_across_read_chunks_is_detected(tmp_path: Path, monkeypatch):
    from darkguard import engine

    sample = tmp_path / "split-eicar.bin"
    sample.write_bytes(b"A" * 31 + EICAR_MARKER + b"B" * 20)
    original = engine._hash_and_check_eicar
    monkeypatch.setattr(engine, "_hash_and_check_eicar", lambda path: original(path, chunk_size=32))
    assert inspect_file(sample)["status"] == "threat"


def test_normal_text_is_not_flagged(tmp_path: Path):
    sample = tmp_path / "notes.txt"
    sample.write_text("This is an ordinary note.", encoding="utf-8")
    assert inspect_file(sample)["status"] == "clean"


def test_double_extension_is_flagged_as_suspicious(tmp_path: Path):
    sample = tmp_path / "invoice.pdf.exe"
    sample.write_bytes(b"not really an executable")
    result = inspect_file(sample)
    assert result["status"] == "suspicious"
    assert "disguised" in result["reason"]


def test_sha256_is_stable(tmp_path: Path):
    sample = tmp_path / "data.bin"
    sample.write_bytes(b"darkguard")
    assert len(sha256_file(sample)) == 64


def test_missing_file_returns_error_instead_of_crashing(tmp_path: Path):
    result = inspect_file(tmp_path / "does-not-exist.bin")
    assert result["status"] == "error"
    assert "does not exist" in result["reason"]


def test_scan_progress_counts_clean_files(tmp_path: Path):
    from darkguard.engine import scan_path

    (tmp_path / "one.txt").write_text("one", encoding="utf-8")
    (tmp_path / "two.txt").write_text("two", encoding="utf-8")
    updates = []

    findings = scan_path(tmp_path, lambda count, current: updates.append((count, current)))

    assert findings == []
    assert [count for count, _ in updates] == [1, 2]
    assert all(Path(current).is_file() for _, current in updates)

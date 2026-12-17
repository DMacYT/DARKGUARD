from pathlib import Path

from darkguard.engine import EICAR_MARKER, inspect_file, sha256_file


def test_eicar_signature_is_detected(tmp_path: Path):
    sample = tmp_path / "eicar.com"
    sample.write_bytes(EICAR_MARKER)
    result = inspect_file(sample)
    assert result["status"] == "threat"
    assert "EICAR" in result["reason"]


def test_normal_text_is_not_flagged(tmp_path: Path):
    sample = tmp_path / "notes.txt"
    sample.write_text("This is an ordinary note.", encoding="utf-8")
    assert inspect_file(sample)["status"] == "clean"


def test_sha256_is_stable(tmp_path: Path):
    sample = tmp_path / "data.bin"
    sample.write_bytes(b"darkguard")
    assert len(sha256_file(sample)) == 64

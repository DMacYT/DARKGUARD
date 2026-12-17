from pathlib import Path

from darkguard import dns_monitor, process_tools, reports, scheduler, threat_intel, updater


def test_hash_lookup_never_uploads_file_contents(tmp_path, monkeypatch):
    file_path = tmp_path / "sample.bin"
    file_path.write_bytes(b"private sample")
    digest = threat_intel.file_sha256(file_path)
    assert len(digest) == 64
    assert threat_intel.lookup_hash(digest, api_key="")["status"] == "not_configured"


def test_hash_lookup_rejects_invalid_hash():
    assert threat_intel.lookup_hash("not-a-hash", api_key="x")["status"] == "error"


def test_process_tree_has_expected_shape():
    rows = process_tools.process_tree()
    assert isinstance(rows, list)
    if rows:
        assert {"pid", "ppid", "name", "path", "command"} <= rows[0].keys()


def test_dns_cache_graceful_off_windows(monkeypatch):
    monkeypatch.setattr(dns_monitor.os, "name", "posix")
    assert dns_monitor.dns_cache() == ([], "Windows only")


def test_scheduler_save_and_reload(tmp_path, monkeypatch):
    monkeypatch.setattr(scheduler, "ROOT", tmp_path)
    monkeypatch.setattr(scheduler, "CONFIG", tmp_path / "schedule.json")
    result = scheduler.save_schedule(True, 12, str(tmp_path))
    assert result["enabled"] is True
    assert scheduler.load_schedule()["interval_hours"] == 12


def test_scheduler_rejects_invalid_interval(tmp_path):
    try:
        scheduler.save_schedule(True, 7, str(tmp_path))
    except ValueError:
        pass
    else:
        raise AssertionError("Expected invalid interval to be rejected")


def test_report_escapes_html(tmp_path):
    target = tmp_path / "report.html"
    reports.export_html_report([{"type": "<script>", "message": "<b>unsafe</b>"}], target)
    content = target.read_text(encoding="utf-8")
    assert "&lt;script&gt;" in content
    assert "<script>" not in content


def test_updater_has_release_url():
    assert updater.RELEASES_PAGE.startswith("https://github.com/")

from darkguard import monitor, startup


def test_registry_run_paths_are_valid_single_separator():
    paths = [path for path, _hive in startup.RUN_KEYS]
    assert all(path.count(chr(92)) == 4 for path in paths)
    assert all(path.endswith((chr(92) + "Run", chr(92) + "RunOnce")) for path in paths)


def test_file_monitor_can_be_created_without_starting():
    watcher = monitor.FileMonitor(lambda _event: None)
    assert watcher.running is False
    watcher.stop()


def test_handler_tracks_burst_and_throttles_alerts(tmp_path, monkeypatch):
    class DummyThread:
        def __init__(self, *args, **kwargs):
            pass
        def start(self):
            pass

    monkeypatch.setattr(monitor, "Thread", DummyThread)
    events = []
    handler = monitor._Handler(events.append)
    for index in range(26):
        handler._queue(str(tmp_path / f"file-{index}.txt"))
    alerts = [event for event in events if event.get("status") == "ransomware_alert"]
    assert len(alerts) == 1
    assert "bulk operations" in alerts[0]["reason"]

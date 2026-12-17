from darkguard import network, security, startup


def test_network_connections_returns_list():
    result = network.connections()
    assert isinstance(result, list)
    for row in result:
        assert {"pid", "process", "local", "remote", "status"} <= row.keys()


def test_defender_status_is_graceful_off_windows(monkeypatch):
    monkeypatch.setattr(security.os, "name", "posix")
    assert security.defender_status()["available"] is False


def test_signature_status_is_graceful_off_windows(monkeypatch):
    monkeypatch.setattr(security.os, "name", "posix")
    assert security.signature_status("sample.exe")["status"] == "unavailable"


def test_startup_entries_empty_off_windows(monkeypatch):
    monkeypatch.setattr(startup.os, "name", "posix")
    assert startup.entries() == []

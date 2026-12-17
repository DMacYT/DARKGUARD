from darkguard import system_info


class FakeProcess:
    def __init__(self, info):
        self.info = info


def test_process_cpu_is_normalized_to_whole_machine(monkeypatch):
    monkeypatch.setattr(system_info.psutil, "cpu_count", lambda: 12)
    monkeypatch.setattr(system_info.psutil, "cpu_percent", lambda interval=None: 25.0)
    monkeypatch.setattr(system_info, "_gpu_process_memory", lambda: (None, {}))
    rows = [
        FakeProcess({"pid": 0, "name": "System Idle Process", "username": None,
                     "cpu_percent": 900.0, "memory_info": None, "memory_percent": 0,
                     "exe": "", "status": "running", "num_threads": 1, "create_time": 0}),
        FakeProcess({"pid": 42, "name": "worker.exe", "username": "user",
                     "cpu_percent": 120.0, "memory_info": None, "memory_percent": 0,
                     "exe": "", "status": "running", "num_threads": 2, "create_time": 0}),
    ]
    monkeypatch.setattr(system_info.psutil, "process_iter", lambda attrs: rows)

    result = system_info.processes()

    idle = next(row for row in result if row["pid"] == 0)
    worker = next(row for row in result if row["pid"] == 42)
    assert idle["cpu"] == 75.0
    assert worker["cpu"] == 10.0
    assert all(0 <= row["cpu"] <= 100 for row in result)


def test_process_cpu_never_exceeds_one_hundred(monkeypatch):
    monkeypatch.setattr(system_info.psutil, "cpu_count", lambda: 4)
    monkeypatch.setattr(system_info.psutil, "cpu_percent", lambda interval=None: 0.0)
    monkeypatch.setattr(system_info, "_gpu_process_memory", lambda: (None, {}))
    proc = FakeProcess({"pid": 7, "name": "busy.exe", "username": "user",
                        "cpu_percent": 900.0, "memory_info": None, "memory_percent": 0,
                        "exe": "", "status": "running", "num_threads": 1, "create_time": 0})
    monkeypatch.setattr(system_info.psutil, "process_iter", lambda attrs: [proc])
    assert system_info.processes()[0]["cpu"] == 100.0

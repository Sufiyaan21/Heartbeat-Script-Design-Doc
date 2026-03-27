import subprocess
from datetime import datetime, timezone


RESULT_MAP = {
    0: "Success",
    267008: "Ready (0x41300)",
    267009: "Running (0x41301)",
    267010: "Disabled (0x41302)",
    267011: "Has not run yet (0x41303)",
}


def _run_ps(command: str) -> str:
    completed = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError((completed.stderr or completed.stdout).strip())
    return completed.stdout.strip()


def _safe_last_result(value: str) -> int:
    try:
        return int(value)
    except ValueError:
        return -1


def run(task_name: str = "HeartBeatDigest") -> int:
    try:
        exists = _run_ps(
            f"$t=Get-ScheduledTask -TaskName '{task_name}' -ErrorAction SilentlyContinue; if($t){{'yes'}} else {{'no'}}"
        )
    except RuntimeError as exc:
        print(f"Task check failed: {exc}")
        return 1

    if exists != "yes":
        print(f"Task not found: {task_name}")
        return 1

    info_cmd = (
        f"$i=Get-ScheduledTaskInfo -TaskName '{task_name}'; "
        "Write-Output ($i.LastRunTime.ToString('s')); "
        "Write-Output ($i.NextRunTime.ToString('s')); "
        "Write-Output $i.LastTaskResult"
    )

    try:
        raw = _run_ps(info_cmd).splitlines()
    except RuntimeError as exc:
        print(f"Task info failed: {exc}")
        return 1

    if len(raw) < 3:
        print("Unexpected scheduler output")
        return 1

    last_run = raw[0].strip()
    next_run = raw[1].strip()
    last_result = _safe_last_result(raw[2].strip())
    result_label = RESULT_MAP.get(last_result, f"Unknown ({last_result})")

    print("Phase 5 Health")
    print(f"Task: {task_name}")
    print(f"CheckedAt: {datetime.now(timezone.utc).isoformat()}")
    print(f"LastRunTime: {last_run}")
    print(f"NextRunTime: {next_run}")
    print(f"LastTaskResult: {last_result} -> {result_label}")

    return 0


if __name__ == "__main__":
    raise SystemExit(run())

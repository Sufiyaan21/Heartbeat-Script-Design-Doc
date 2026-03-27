import ctypes
from ctypes import wintypes


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD),
    ]


def idle_seconds_windows() -> float:
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(LASTINPUTINFO)

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    if not user32.GetLastInputInfo(ctypes.byref(info)):
        return 0.0

    tick_count = kernel32.GetTickCount()
    elapsed_ms = tick_count - info.dwTime
    return max(0.0, elapsed_ms / 1000.0)


def is_user_active(idle_threshold_minutes: int) -> bool:
    if idle_threshold_minutes <= 0:
        return True

    try:
        idle_seconds = idle_seconds_windows()
    except Exception:
        # If idle detection fails, fail open so heartbeat still runs.
        return True

    return idle_seconds < (idle_threshold_minutes * 60)

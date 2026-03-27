from .activity_guard import is_user_active
from .config import AppConfig
from .main import run_dry


def run() -> int:
    config = AppConfig.from_env()

    if config.enable_active_guard and not is_user_active(config.idle_threshold_minutes):
        print(
            "Heartbeat skipped: user inactive "
            f"for at least {config.idle_threshold_minutes} minutes"
        )
        return 0

    run_dry()
    return 0


if __name__ == "__main__":
    raise SystemExit(run())

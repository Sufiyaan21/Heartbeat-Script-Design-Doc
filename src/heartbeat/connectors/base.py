from abc import ABC, abstractmethod

from ..models import Event


class ConnectorFetchError(Exception):
    def __init__(self, source: str, reason: str):
        super().__init__(f"{source}:{reason}")
        self.source = source
        self.reason = reason


class SourceConnector(ABC):
    name: str

    @abstractmethod
    def fetch_events(self, window_minutes: int) -> list[Event]:
        """Fetch and normalize source data into canonical Event objects."""
        raise NotImplementedError

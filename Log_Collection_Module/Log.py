from abc import ABC, abstractmethod
from pathlib import Path
from Log_Collection_Module.RawLog import RawLog


# Abstract class
class Log(ABC):

    path : Path

    @abstractmethod
    def fetch(self) -> RawLog:
        pass

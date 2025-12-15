from pathlib import Path
from typing import Dict, Any
from datetime import datetime

class ParsedLog:
    path : Path
    timeFetched : datetime
    fields : Dict[str, Any]
    isAnomalous : bool

    def __init__(self, path : Path, timeFetched : datetime, fields : Dict[str, Any]):
        self.path = path
        self.timeFetched = timeFetched
        self.fields = fields
        self.isAnomalous = False
        self.isFalsePositive = False
    



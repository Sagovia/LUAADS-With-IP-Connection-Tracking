from pathlib import Path
class RawLog():

    rawLines : list[str]
    path : Path
    timeFetched : float


    def __init__(self, rawLines : list[str], path : Path, timeFetched : float):
        self.rawLines = rawLines
        self.path = path
        self.timeFetched = timeFetched
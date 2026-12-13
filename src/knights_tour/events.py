"""A bounded prefix of reversible steps, independent of the web layer."""


class Recorder:
    def __init__(self, limit: int):
        if type(limit) is not int or limit < 1:
            raise ValueError("Expected a positive event limit")
        self.limit = limit
        self.events: list[dict] = []
        self.truncated = False

    def emit(self, kind: str, **fields) -> None:
        if len(self.events) < self.limit:
            self.events.append(dict(kind=kind, **fields))
        else:
            self.truncated = True

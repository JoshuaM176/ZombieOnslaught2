class Globals:
    __slots__ = ["frame_time"]

    def __init__(self) -> None:
        self.frame_time = 1 / 60


GLOBALS = Globals()

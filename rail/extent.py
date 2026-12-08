from dataclasses import dataclass

PAGE = 64 * 1024
PAGES = 8


@dataclass(frozen=True)
class Extent:
    first: int
    count: int

    def __post_init__(self):
        if not (0 <= self.first < PAGES and 1 <= self.count <= PAGES - self.first):
            raise ValueError('extent outside device')

    @property
    def start(self):
        return self.first * PAGE

    @property
    def size(self):
        return self.count * PAGE

    def pages(self):
        return range(self.first, self.first + self.count)


def check_count(count):
    if type(count) is not int or not 1 <= count <= PAGES:
        raise ValueError('device page count outside 1..8')

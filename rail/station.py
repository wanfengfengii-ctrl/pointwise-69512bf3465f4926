from .arena import Arena
from .receiver import Receiver
from .review import ReviewDesk


class Station:
    def __init__(self):
        arena = Arena()
        self.review = ReviewDesk(arena)
        self.receiver = Receiver(arena, self.review)

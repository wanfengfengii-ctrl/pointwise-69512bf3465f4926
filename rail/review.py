from .cursor import Cursor
from .placement import choose_span

MAX_CURSORS = 2


class ReviewDesk:
    def __init__(self, arena):
        self._arena = arena
        self._pending = None
        self._cursors = []

    @property
    def pending(self):
        return None if self._pending is None else self._pending.receipt

    def cursors(self):
        self._cursors = [cursor for cursor in self._cursors if not cursor.closed]
        return tuple(self._cursors)

    def occupied(self):
        return {page for cursor in self.cursors() for page in cursor.pinned_pages()}

    def accept(self, original):
        if self._pending is not None:
            raise RuntimeError('previous original awaits disposition')
        self._pending = original

    def take(self):
        if self._pending is None:
            return None
        if len(self.cursors()) == MAX_CURSORS:
            raise RuntimeError('two reviews are open')
        cursor = Cursor(self._arena, self._pending)
        self._cursors.append(cursor)
        self._pending = None
        return cursor

    def discard(self):
        self._pending = None

    def reserve(self, pages, head):
        return choose_span(pages, head, self.cursors())

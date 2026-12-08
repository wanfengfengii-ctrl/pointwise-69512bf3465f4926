from .extent import PAGE


class Cursor:
    """Independent review of an accepted original.

    ``position`` is the absolute arena offset of the next unread sample byte
    and ``end`` one past the last sample byte.  While the review is open its
    unread bytes may be relocated to a free page-aligned home so that pages it
    has already read can be reused by a new delivery; the bytes keep their
    order and the cursor simply continues from the new place.
    """

    def __init__(self, arena, original):
        self._arena = arena
        self._original = original
        self._position = original.base
        self._end = original.base + original.length
        self._closed = False

    @property
    def receipt(self):
        return self._original.receipt

    @property
    def closed(self):
        return self._closed

    @property
    def position(self):
        return self._position

    @property
    def pending(self):
        return max(0, self._end - self._position)

    def pending_pages(self):
        if self._closed or self.pending <= 0:
            return 0
        start = self._position
        return (start % PAGE + self.pending + PAGE - 1) // PAGE

    def pinned_pages(self):
        if self._closed or self.pending <= 0:
            return ()
        start = self._position
        return range(start // PAGE, (start + self.pending - 1) // PAGE + 1)

    def relocate(self, first):
        """Copy the unread bytes to start at page ``first``.

        Source and destination are disjoint pages chosen by the placement
        planner, so a forward page-wise copy never overwrites a page that is
        still to be read.
        """
        pending = self.pending
        if pending <= 0:
            return
        target = first * PAGE
        if target == self._position:
            return
        self._arena.move(self._position, target, pending)
        self._position = target
        self._end = target + pending

    def read(self, limit):
        if self._closed:
            raise RuntimeError('review is closed')
        if type(limit) is not int or limit <= 0:
            raise ValueError('positive byte limit required')
        length = min(limit, self.pending, PAGE - self._position % PAGE)
        if length <= 0:
            return b''
        raw = self._arena.read(self._position, length)
        self._position += length
        return raw

    def close(self):
        self._closed = True

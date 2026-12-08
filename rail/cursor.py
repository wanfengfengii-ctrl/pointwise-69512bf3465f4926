class Cursor:
    def __init__(self, arena, original):
        self._arena = arena
        self._original = original
        self._consumed = 0
        self._closed = False

    @property
    def receipt(self):
        return self._original.receipt

    @property
    def closed(self):
        return self._closed

    def pinned_pages(self):
        if self.closed or self._consumed == self._original.length:
            return ()
        return self._original.extent.pages()

    def read(self, limit):
        if self.closed:
            raise RuntimeError('review is closed')
        if type(limit) is not int or limit <= 0:
            raise ValueError('positive byte limit required')
        start, length = self._original.portion(self._consumed, limit)
        if not length:
            return b''
        raw = self._arena.read(start, length)
        self._consumed += length
        return raw

    def close(self):
        self._closed = True

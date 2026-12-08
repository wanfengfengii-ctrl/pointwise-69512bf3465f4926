from .decode import inspect
from .device import DeviceWrite
from .extent import Extent, PAGES, check_count
from .placement import first_fit


class Receiver:
    def __init__(self, arena, review):
        self._arena = arena
        self._review = review
        self._head = 0
        self._write = None

    def begin(self, pages):
        check_count(pages)
        if self._write is not None or self._review.pending is not None:
            return False
        occupied = self._review.occupied()
        if len(occupied) + pages > PAGES:
            return False
        extent = first_fit(pages, self._head, occupied)
        if extent is None:
            start = self._head if self._head + pages <= PAGES else 0
            extent = Extent(start, pages)
        self._write = DeviceWrite(self._arena, extent)
        self._head = (extent.first + extent.count) % PAGES
        return True

    def feed(self, fragment):
        if self._write is None:
            raise RuntimeError('no active transfer')
        self._write.feed(fragment)

    def finish(self):
        if self._write is None:
            raise RuntimeError('no active transfer')
        write = self._write
        self._write = None
        if not write.complete:
            return None
        try:
            original = inspect(self._arena, write.extent)
        except ValueError:
            return None
        self._review.accept(original)
        return original.receipt

    def cancel(self):
        self._write = None

from .extent import PAGE, PAGES


class Arena:
    def __init__(self):
        self._bytes = bytearray(PAGES * PAGE)

    def window(self, start, length):
        if start < 0 or length < 0 or start + length > len(self._bytes):
            raise ValueError('arena window outside device')
        return memoryview(self._bytes)[start:start + length]

    def write(self, start, data):
        self.window(start, len(data))[:] = data

    def read(self, start, length):
        return bytes(self.window(start, length))

    def move(self, source, target, length):
        """Copy ``length`` bytes preserving order, without an outside buffer.

        A single slice assignment copies like ``memmove``: the buffer itself
        is used as the working storage, overlapping source and destination
        included, so no staging copy is made outside the device.
        """
        if source == target:
            return
        self.window(target, length)[:] = self.window(source, length)

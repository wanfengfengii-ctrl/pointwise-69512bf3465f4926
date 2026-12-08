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

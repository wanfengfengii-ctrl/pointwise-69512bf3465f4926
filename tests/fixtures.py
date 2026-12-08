from rail.encode import encode
from rail.extent import PAGE
from rail.wire_header import HEADER
from rail.wire_length import max_samples

STRIDE = 49151


def frame(block_id, pages, extreme=False):
    samples = [block_id * 200 + i % 251 for i in range(max_samples(pages))]
    if extreme:
        samples[0:2] = [-32768, 32767]
    return encode(block_id, samples)


def raw(frame_bytes):
    return memoryview(frame_bytes)[HEADER.size:-4]


def feed_from(receiver, frame_bytes, offset=0, stride=STRIDE):
    view = memoryview(frame_bytes)
    for start in range(offset, len(view), stride):
        receiver.feed(bytes(view[start:start + stride]))


def send(station, frame_bytes, stride=STRIDE):
    receiver = station.receiver
    if not receiver.begin(len(frame_bytes) // PAGE):
        return False, None
    feed_from(receiver, frame_bytes, stride=stride)
    return True, receiver.finish()


def compare_next(cursor, expected, offset, limit):
    received = cursor.read(limit)
    end = offset + len(received)
    matched = bool(received) and received == expected[offset:end]
    return matched, end


def compare_tail(cursor, expected, offset):
    matched = True
    while offset < len(expected):
        match, end = compare_next(cursor, expected, offset, 8191)
        if end == offset:
            return False
        matched = matched and match
        offset = end
    return matched and cursor.read(1) == b''


def compare_prefix(cursor, expected, stop):
    offset = 0
    while offset < stop:
        matched, end = compare_next(cursor, expected, offset, stop - offset)
        if not matched or end == offset:
            return False
        offset = end
    return True


class CheckedCursor:
    def __init__(self, cursor, expected):
        self.cursor = cursor
        self.receipt = cursor.receipt
        self.expected = expected
        self.offset = 0
        self.matched = True

    def read(self, limit):
        piece = self.cursor.read(limit)
        end = self.offset + len(piece)
        self.matched = self.matched and piece == self.expected[self.offset:end]
        self.offset = end
        return piece

    @property
    def complete(self):
        return self.matched and self.offset == len(self.expected)

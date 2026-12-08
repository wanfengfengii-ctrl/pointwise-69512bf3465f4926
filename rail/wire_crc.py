from struct import Struct
from zlib import crc32

TRAILER = Struct('<I')


def seal(frame):
    end = len(frame) - TRAILER.size
    TRAILER.pack_into(frame, end, crc32(memoryview(frame)[:end]))


def verify(frame):
    end = len(frame) - TRAILER.size
    return crc32(frame[:end]) == TRAILER.unpack_from(frame, end)[0]

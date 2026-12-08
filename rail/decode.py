from .counts import signed_counts
from .measurement import Extremes
from .original import Original
from .wire_crc import verify
from .wire_header import HEADER, unpack_header
from .wire_length import pages_for, payload_end


def inspect(arena, extent):
    frame = arena.window(extent.start, extent.size)
    block_id, count = unpack_header(frame)
    if pages_for(count) != extent.count or not verify(frame):
        raise ValueError('bad frame length or checksum')
    extremes = Extremes()
    extremes.add(signed_counts(frame[HEADER.size:payload_end(count)]))
    return Original.from_extent(extent, extremes.receipt(block_id))

from .counts import write_counts
from .extent import PAGE
from .wire_crc import seal
from .wire_header import HEADER, pack_header
from .wire_length import pages_for


def encode(block_id, samples):
    count = len(samples)
    frame = bytearray(pages_for(count) * PAGE)
    pack_header(frame, block_id, count)
    write_counts(frame, HEADER.size, samples)
    seal(frame)
    return frame

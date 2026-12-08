from .extent import PAGE, PAGES
from .wire_crc import TRAILER
from .wire_header import HEADER

SAMPLE_SIZE = 2


def payload_end(count):
    return HEADER.size + count * SAMPLE_SIZE


def pages_for(count):
    total = payload_end(count) + TRAILER.size
    pages = (total + PAGE - 1) // PAGE
    if count < 0 or pages > PAGES:
        raise ValueError('sample count outside frame capacity')
    return pages


def max_samples(pages):
    return (pages * PAGE - HEADER.size - TRAILER.size) // SAMPLE_SIZE

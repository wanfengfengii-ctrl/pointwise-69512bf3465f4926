from .counts import I16, signed_counts
from .extent import PAGE
from .measurement import Extremes


def measure_original(cursor):
    extremes = Extremes()
    low_byte = None
    while True:
        fragment = cursor.read(PAGE // 2)
        if not fragment:
            break
        start = 0
        end = len(fragment)
        if low_byte is not None:
            word = low_byte | fragment[0] << 8
            extremes.add((word - 65536 if word >= 32768 else word,))
            low_byte = None
            start = 1
        stop = end - (end - start) % I16.size
        if stop < end:
            low_byte = fragment[stop]
        if start < stop:
            extremes.add(signed_counts(memoryview(fragment)[start:stop]))
        del fragment
    if low_byte is not None:
        raise ValueError('partial sample in reviewed original')
    return extremes.receipt(cursor.receipt.block_id)

from struct import Struct

MAGIC = b'RVB1'
HEADER = Struct('<4sIII')


def pack_header(target, block_id, count):
    if type(block_id) is not int or not 0 <= block_id <= 0xffffffff:
        raise ValueError('block id outside uint32')
    HEADER.pack_into(target, 0, MAGIC, block_id, count, 0)


def unpack_header(frame):
    magic, block_id, count, reserved = HEADER.unpack_from(frame)
    if magic != MAGIC or reserved:
        raise ValueError('bad frame header')
    return block_id, count

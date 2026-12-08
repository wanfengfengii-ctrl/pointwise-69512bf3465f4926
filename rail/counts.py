from struct import Struct, iter_unpack

I16 = Struct('<h')


def write_counts(frame, offset, samples):
    for sample in samples:
        if type(sample) is not int or not -32768 <= sample <= 32767:
            raise ValueError('sample outside signed 16 bit range')
        I16.pack_into(frame, offset, sample)
        offset += I16.size


def signed_counts(raw):
    return (value for (value,) in iter_unpack(I16.format, raw))

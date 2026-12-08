from .extent import PAGE


def chunks(stream, size):
    if type(size) is not int or not 1 <= size <= PAGE:
        raise ValueError('fragment size outside device limit')
    while True:
        fragment = stream.read(size)
        if not fragment:
            return
        yield fragment
        del fragment

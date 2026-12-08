def transfer(receiver, pages, fragments):
    if not receiver.begin(pages):
        return 'busy', None
    try:
        for fragment in fragments:
            receiver.feed(fragment)
            del fragment
        receipt = receiver.finish()
    except BaseException:
        receiver.cancel()
        raise
    return ('accepted', receipt) if receipt is not None else ('rejected', None)

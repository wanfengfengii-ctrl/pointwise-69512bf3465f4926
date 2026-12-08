from .extent import PAGE, PAGES, Extent


def _runs(free, count):
    for first in range(PAGES - count + 1):
        if all(first + step in free for step in range(count)):
            yield first


def _homes(movers, free, index=0, taken=frozenset(), plan=None):
    """Brute-force contiguous aligned homes for every relocated review."""
    plan = {} if plan is None else plan
    if index == len(movers):
        return dict(plan)
    mover = movers[index]
    need = mover.pending_pages()
    for first in _runs(free - taken, need):
        plan[mover] = first
        result = _homes(movers, free, index + 1, taken | frozenset(range(first, first + need)), plan)
        if result is not None:
            return result
        del plan[mover]
    return None


def _dest(mover, home):
    return set(range(home, home + mover.pending_pages()))


def _order(movers, homes):
    """Copy order in which no destination holds bytes still to be copied."""
    order = []
    pending = list(movers)
    while pending:
        progress = False
        for mover in pending:
            dest = _dest(mover, homes[mover])
            clash = any(dest.intersection(cursor.pinned_pages())
                        for cursor in pending if cursor is not mover)
            if not clash:
                order.append(mover)
                pending.remove(mover)
                progress = True
                break
        if not progress:
            return None
    return order


def _plan(run, cursors):
    pinned = {page for cursor in cursors for page in cursor.pinned_pages()}
    if run.isdisjoint(pinned):
        return [], {}
    movers = [cursor for cursor in cursors if run & set(cursor.pinned_pages())]
    others = {page for cursor in cursors if cursor not in movers
              for page in cursor.pinned_pages()}
    free = frozenset(set(range(PAGES)) - run - others)
    homes = _homes(movers, free)
    if homes is None:
        return None
    order = _order(movers, homes)
    if order is None:
        return None
    return order, homes


def choose_span(pages, head, cursors):
    """Pick a device extent for a new delivery without breaking open reviews.

    Every delivery owns whole pages: the device always transfers
    ``pages * PAGE`` bytes.  A page that still holds unread sample bytes of an
    open review may not be overwritten, but those bytes can be copied verbatim
    (in review order) to free page-aligned runs first.  Pages whose sample
    bytes are already read, or which only held a header, padding or checksum,
    are free to reuse.  The copies are ordered so that no copy lands on bytes
    that another review has not copied yet; each copy is a single overlapping
    move, so it never loses its own source bytes either.
    """
    for step in range(PAGES):
        first = (head + step) % PAGES
        if first + pages > PAGES:
            continue
        run = set(range(first, first + pages))
        plan = _plan(run, cursors)
        if plan is None:
            continue
        order, homes = plan
        for mover in order:
            mover.relocate(homes[mover])
        return Extent(first, pages)
    return None

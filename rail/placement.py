from .extent import Extent, PAGES


def first_fit(count, head, occupied):
    for step in range(PAGES):
        start = (head + step) % PAGES
        end = start + count
        if end <= PAGES and occupied.isdisjoint(range(start, end)):
            return Extent(start, count)
    return None

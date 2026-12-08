from dataclasses import asdict

from .decision import retest_status
from .quality import measure_original
from .record import transfer
from .source import chunks


def review_delivery(station, stream, pages, threshold, fragment_size):
    state, receipt = transfer(station.receiver, pages, chunks(stream, fragment_size))
    if state != 'accepted':
        return {'state': state}
    cursor = station.review.take()
    try:
        checked = measure_original(cursor)
    finally:
        cursor.close()
    if checked != receipt:
        raise ValueError('received and reviewed measurements disagree')
    return {'state': state, **asdict(checked), 'decision': retest_status(checked, threshold)}

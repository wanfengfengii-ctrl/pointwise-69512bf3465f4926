import argparse
import json
import tracemalloc

from rail.decision import retest_status
from rail.extent import PAGE
from rail.quality import measure_original
from rail.station import Station
from rail.wire_length import max_samples
from tests.fixtures import (STRIDE, CheckedCursor, compare_next, compare_prefix,
                            compare_tail, feed_from, frame, raw, send)

MARKER = 'RAIL_REVIEW_HANDOFF_MISMATCH'


def staged(old_pages):
    station = Station()
    a_frame, c_frame, b_frame = frame(1, old_pages), frame(3, 2), frame(2, old_pages)
    if send(station, a_frame)[1] is None:
        raise RuntimeError('fixture could not send A')
    a = station.review.take()
    if send(station, c_frame)[1] is None:
        raise RuntimeError('fixture could not send C')
    c = station.review.take()
    if send(station, b_frame)[1] is None:
        raise RuntimeError('fixture could not send B')
    if not compare_tail(c, raw(c_frame), 0):
        raise RuntimeError('fixture could not review C')
    c.close()
    b = station.review.take()
    return station, a, b, raw(a_frame), raw(b_frame)


def fragmented_bad():
    station, a, b, a_raw, b_raw = staged(2)
    bad, good = frame(4, 4), frame(5, 4, extreme=True)
    bad[-1] ^= 1
    tracemalloc.start()
    try:
        receiver = station.receiver
        began = receiver.begin(4)
        if began:
            receiver.feed(bytes(memoryview(bad)[:STRIDE]))
            a_pause, a_pos = compare_next(a, a_raw, 0, 11)
            b_pause, b_pos = compare_next(b, b_raw, 0, 13)
            feed_from(receiver, bad, STRIDE)
            rejected = receiver.finish() is None and station.review.pending is None
        else:
            a_pause = b_pause = None
            a_pos = b_pos = 0
            rejected = False
        a_after, a_pos = compare_next(a, a_raw, a_pos, 17)
        b_after, b_pos = compare_next(b, b_raw, b_pos, 19)
        began_good, receipt = send(station, good)
        good_receipt = (began_good and receipt is not None and receipt.block_id == 5
                        and receipt.sample_count == max_samples(4) and receipt.peak_to_peak == 65535
                        and station.review.pending == receipt)
        a_tail = compare_tail(a, a_raw, a_pos)
        b_tail = compare_tail(b, b_raw, b_pos)
        a.close()
        b.close()
        good_original = False
        if good_receipt:
            cursor = station.review.take()
            observed = CheckedCursor(cursor, raw(good))
            checked = measure_original(observed)
            cursor.close()
            good_original = (observed.complete and checked == receipt and retest_status(checked, 24000) == 'retest'
                             and station.review.take() is None)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {'began_bad': began, 'rejected_bad': rejected, 'a_during_pause': a_pause,
            'b_during_pause': b_pause, 'a_after_rejection': a_after, 'b_after_rejection': b_after,
            'a_tail': a_tail, 'b_tail': b_tail, 'good_receipt': good_receipt,
            'good_review': good_original, 'peak_traced_bytes': peak,
            'within_budget': peak <= PAGE}


def release_page():
    station, a, b, a_raw, b_raw = staged(3)
    a_pos = b_pos = PAGE - 16
    a_first = compare_prefix(a, a_raw, a_pos)
    b_first = compare_prefix(b, b_raw, b_pos)
    began, receipt = send(station, frame(6, 4))
    return {'first_pages': a_first and b_first,
            'good_while_open': began and receipt is not None and receipt.block_id == 6,
            'a_rest': compare_tail(a, a_raw, a_pos), 'b_rest': compare_tail(b, b_raw, b_pos)}


CASES = {'fragmented-bad': fragmented_bad, 'release-page': release_page}


def failed(report):
    return any(value is not True for key, value in report.items() if key != 'peak_traced_bytes')


def main():
    parser = argparse.ArgumentParser(description='Replay the RVB1 review incident')
    parser.add_argument('--case', choices=CASES)
    args = parser.parse_args()
    failed_cases = []
    for name in (CASES if args.case is None else [args.case]):
        report = CASES[name]()
        print(json.dumps({'case': name, **report}, sort_keys=True))
        if failed(report):
            failed_cases.append(name)
    if failed_cases:
        print(MARKER, ','.join(failed_cases))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

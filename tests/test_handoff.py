import unittest

from incident import failed, fragmented_bad, release_page
from rail.extent import PAGE
from rail.station import Station
from tests.fixtures import compare_tail, frame, send
from rail.encode import encode


class HandoffTests(unittest.TestCase):
    def test_live_reviews_during_rejection_and_next_delivery(self):
        report = fragmented_bad()
        self.assertFalse(failed(report), report)

    def test_two_retired_pages_make_room_while_reviews_stay_open(self):
        report = release_page()
        self.assertFalse(failed(report), report)

    def test_page_with_only_trailer_does_not_count_as_unread(self):
        station = Station()
        old = encode(1, [3] * ((PAGE - 16) // 2))
        self.assertEqual(len(old), 2 * PAGE)
        self.assertIsNotNone(send(station, old)[1])
        cursor = station.review.take()
        self.assertIsNotNone(send(station, frame(2, 7))[1])
        self.assertTrue(compare_tail(cursor, memoryview(old)[16:PAGE], 0))

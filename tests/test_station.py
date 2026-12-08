import unittest

from rail.encode import encode
from rail.extent import PAGE
from rail.station import Station
from tests.fixtures import compare_tail, feed_from, frame, raw, send


class StationTests(unittest.TestCase):
    def test_disposition_and_independent_reviews(self):
        station = Station()
        one, two = frame(1, 2), frame(2, 2)
        self.assertIsNotNone(send(station, one)[1])
        self.assertFalse(station.receiver.begin(1))
        a = station.review.take()
        self.assertIsNotNone(send(station, two)[1])
        b = station.review.take()
        self.assertIsNotNone(send(station, encode(3, (3,)))[1])
        with self.assertRaises(RuntimeError):
            station.review.take()
        station.review.discard()
        self.assertIsNone(station.review.take())
        self.assertTrue(compare_tail(b, raw(two), 0))
        self.assertTrue(compare_tail(a, raw(one), 0))
        a.close()
        with self.assertRaises(RuntimeError):
            a.read(1)

    def test_only_one_transfer_and_real_exhaustion(self):
        station = Station()
        data = frame(1, 8)
        self.assertTrue(station.receiver.begin(8))
        self.assertFalse(station.receiver.begin(1))
        feed_from(station.receiver, data, stride=PAGE)
        self.assertIsNotNone(station.receiver.finish())
        cursor = station.review.take()
        self.assertFalse(station.receiver.begin(1))
        cursor.close()
        self.assertTrue(station.receiver.begin(8))
        station.receiver.cancel()
        self.assertTrue(station.receiver.begin(1))

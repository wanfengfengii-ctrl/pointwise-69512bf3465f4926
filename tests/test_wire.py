import unittest
from struct import pack_into

from rail.encode import encode
from rail.extent import PAGE
from rail.measurement import Receipt
from rail.station import Station
from rail.wire_crc import seal
from tests.fixtures import compare_tail, feed_from, send


class WireTests(unittest.TestCase):
    def test_signed_samples_across_fragment_boundaries(self):
        station = Station()
        data = encode(20, (-32768, -1, 0, 32767))
        self.assertTrue(station.receiver.begin(1))
        station.receiver.feed(data[:1])
        station.receiver.feed(data[1:17])
        station.receiver.feed(data[17:-1])
        station.receiver.feed(data[-1:])
        self.assertEqual(station.receiver.finish(), Receipt(20, 4, 65535))
        cursor = station.review.take()
        expected = memoryview(b'\x00\x80\xff\xff\x00\x00\xff\x7f')
        self.assertTrue(compare_tail(cursor, expected, 0))

    def test_malformed_frames_are_rejected_and_next_frame_works(self):
        station = Station()
        good = encode(21, (10, -10))
        cases = {}
        for name, offset, value in [('magic', 0, 0), ('reserved', 12, 256),
                                    ('count', 8, 0xffffffff)]:
            current = bytearray(good)
            pack_into('<I', current, offset, value)
            seal(current)
            cases[name] = current
        bad_extent = good + bytearray(PAGE)
        seal(bad_extent)
        cases['wrong-extent'] = bad_extent
        bad_crc = bytearray(good)
        bad_crc[-1] ^= 1
        cases['bad-crc'] = bad_crc
        cases['short-tail'] = good[:-1]
        cases['overshoot'] = good + b'x'
        for name, data in cases.items():
            with self.subTest(name=name):
                pages = 2 if name == 'wrong-extent' else 1
                self.assertTrue(station.receiver.begin(pages))
                feed_from(station.receiver, data)
                self.assertIsNone(station.receiver.finish())
                self.assertIsNone(station.review.take())
                self.assertEqual(send(station, good, PAGE), (True, Receipt(21, 2, 20)))
                station.review.discard()

    def test_empty_original_is_missing_data(self):
        station = Station()
        self.assertEqual(send(station, encode(22, ())), (True, Receipt(22, 0, None)))
        self.assertEqual(station.review.take().read(42), b'')

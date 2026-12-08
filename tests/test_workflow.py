import io
import unittest

from rail.encode import encode
from rail.station import Station
from rail.workflow import review_delivery


class WorkflowTests(unittest.TestCase):
    def test_review_recomputes_retest_decision(self):
        station = Station()
        cases = [((-5, 5), 'retest', 10), ((-4, 5), 'pass', 9), ((), 'no_samples', None)]
        for samples, decision, peak in cases:
            with self.subTest(samples=samples):
                result = review_delivery(station, io.BytesIO(encode(30, samples)), 1, 10, 17)
                self.assertEqual(result, {'state': 'accepted', 'block_id': 30,
                                          'sample_count': len(samples), 'peak_to_peak': peak,
                                          'decision': decision})

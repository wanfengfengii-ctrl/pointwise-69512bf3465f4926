from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Receipt:
    block_id: int
    sample_count: int
    peak_to_peak: Optional[int]


class Extremes:
    def __init__(self):
        self.count = 0
        self.low = 32767
        self.high = -32768

    def add(self, samples):
        for sample in samples:
            self.count += 1
            if sample < self.low:
                self.low = sample
            if sample > self.high:
                self.high = sample

    def receipt(self, block_id):
        peak = self.high - self.low if self.count else None
        return Receipt(block_id, self.count, peak)

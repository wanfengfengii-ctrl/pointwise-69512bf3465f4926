from dataclasses import dataclass

from .measurement import Receipt
from .wire_header import HEADER


@dataclass
class Original:
    """Accepted wire payload and the measurement taken when it was received.

    ``base`` is the absolute arena offset of the first sample byte and
    ``length`` the number of sample bytes.  The header, the padding and the
    checksum are outside this range: once a receipt exists only the samples
    still have to be kept for an open review.
    """

    base: int
    length: int
    receipt: Receipt

    @classmethod
    def from_extent(cls, extent, receipt):
        return cls(extent.start + HEADER.size, receipt.sample_count * 2, receipt)

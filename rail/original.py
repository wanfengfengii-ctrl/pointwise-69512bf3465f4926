from dataclasses import dataclass

from .extent import Extent, PAGE
from .measurement import Receipt
from .wire_header import HEADER
from .wire_length import payload_end


@dataclass(frozen=True)
class Original:
    extent: Extent
    receipt: Receipt

    @property
    def length(self):
        return payload_end(self.receipt.sample_count) - HEADER.size

    def portion(self, consumed, limit):
        first = self.extent.start + HEADER.size + consumed
        length = min(limit, self.length - consumed, PAGE - first % PAGE)
        return first, length

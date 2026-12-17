"""SWARM-1 v0.3, Tables 4–6. One forward flit; valid is a link signal."""
from dataclasses import dataclass


@dataclass(frozen=True)
class FlitItem:
    dst_ep: int
    vc_id: int
    head: int
    tail: int
    keep: int
    data: int

    WIDTH = 157
    # Field, least significant bit, width
    _LAYOUT = (
        ("dst_ep", 149, 8),
        ("vc_id", 146, 3),
        ("head", 145, 1),
        ("tail", 144, 1),
        ("keep", 128, 16),
        ("data", 0, 128),
    )

    def __post_init__(self):
        # Never silently truncate. Allow representable protocol faults.
        for name, _, width in self._LAYOUT:
            value = getattr(self, name)
            if not isinstance(value, int) or not 0 <= value < (1 << width):
                raise ValueError(f"{name} must fit in {width} unsigned bits")

    def pack(self) -> int:
        """Encode the raw bundle, including deliberately malformed stimuli."""
        return sum(getattr(self, name) << shift
                   for name, shift, _ in self._LAYOUT)

    @classmethod
    def unpack(cls, word: int) -> "FlitItem":
        """Decode even illegal VC IDs so the monitor can report them."""
        if not isinstance(word, int) or not 0 <= word < (1 << cls.WIDTH):
            raise ValueError("Expected an unsigned 157-bit bundle")
        return cls(**{name: (word >> shift) & ((1 << width) - 1)
                      for name, shift, width in cls._LAYOUT})

    def validate(self) -> None:
        """Check local protocol rules. Packet order and route need context."""
        if self.vc_id > 4:
            raise ValueError("Illegal VC ID")
        if self.head:
            if self.tail:
                raise ValueError("Single-flit packets are illegal in v0.3")
            if self.dst_ep > 75:
                raise ValueError("Invalid destination")
            if self.dst_ep != ((self.data >> 40) & 0xFF):
                raise ValueError("Destination differs from H0 byte 5")
        elif self.dst_ep:
            raise ValueError("Non-head destination must be zero")
        if not self.tail and self.keep != 0xFFFF:
            raise ValueError("Non-tail flits must have all bytes valid")
        if not self.keep or self.keep & (self.keep + 1):
            raise ValueError("keep must be contiguous ones starting at bit 0")


from dataclasses import dataclass

# Message types
MSG_REQUEST  = 0x01
MSG_GRANT    = 0x02
MSG_REJECT   = 0x03
MSG_DATA     = 0x04
MSG_COMPLETE = 0x05
MSG_EVENT    = 0x06
MSG_FAULT    = 0x07

VALID_MSG_TYPES = {
    MSG_REQUEST, MSG_GRANT, MSG_REJECT,
    MSG_DATA, MSG_COMPLETE, MSG_EVENT, MSG_FAULT
}

HEADER_SIZE = 64
HEADER_VERSION = 1

# Header flags
FLAG_FIRST = 1 << 0
FLAG_LAST = 1 << 1
FLAG_CONTEXT_VALID = 1 << 2

MAX_ENDPOINT = 75


def check_uint(value, size, field_name):
    """Check that value fits in an unsigned field."""

    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{field_name} must be an integer")

    if not 0 <= value < (1 << (8 * size)):
        raise ValueError(
            f"{field_name} must fit in {size} bytes"
        )


def put_le(header, offset, size, value, field_name):
    """Write an unsigned integer using Little Endian."""

    check_uint(value, size, field_name)

    header[offset:offset + size] = value.to_bytes(
        size,
        byteorder="little"
    )


def encode_header(
    *,
    src_ep,
    dst_ep,
    msg_type,
    buffer_id,
    epoch,
    config_id,
    image_id,
    transfer_id,
    op_seq,
    tile,
    chunk,
    offset,
    total_bytes,
    payload,
    status,
    first=False,
    last=False
):
    """Build the 64-byte logical header."""

    if msg_type not in VALID_MSG_TYPES:
        raise ValueError("Invalid message type")

    if not isinstance(payload, bytes):
        raise TypeError("Payload must be bytes")

    # Endpoint validation
    for name, ep in (
        ("src_ep", src_ep),
        ("dst_ep", dst_ep)
    ):
        if not isinstance(ep, int) or isinstance(ep, bool):
            raise TypeError(f"{name} must be an integer")

        if not 0 <= ep <= MAX_ENDPOINT:
            raise ValueError(f"Invalid {name}: {ep}")

    # Payload validation
    if msg_type == MSG_DATA:
        if not 1 <= len(payload) <= 256:
            raise ValueError("DATA payload must be 1..256 bytes")
    elif len(payload) != 0:
        raise ValueError("Control messages must have empty payload")

    if not isinstance(first, bool) or not isinstance(last, bool):
        raise TypeError("first and last must be bool")

    if msg_type != MSG_DATA and (first or last):
        raise ValueError("FIRST/LAST are only for DATA")

    # REQUEST-specific validation
    if msg_type == MSG_REQUEST:
        if status != 0:
            raise ValueError("REQUEST status must be zero")

        if total_bytes <= 0:
            raise ValueError("REQUEST total_bytes must be positive")

    # Create header
    header = bytearray(HEADER_SIZE)

    header[0] = HEADER_VERSION
    header[1] = msg_type

    flags = FLAG_CONTEXT_VALID

    if first:
        flags |= FLAG_FIRST

    if last:
        flags |= FLAG_LAST

    # Header fields
    put_le(header, 2, 2, flags, "flags")

    put_le(header, 4, 1, src_ep, "src_ep")
    put_le(header, 5, 1, dst_ep, "dst_ep")

    put_le(header, 6, 2, buffer_id, "buffer_id")

    put_le(header, 8, 4, epoch, "epoch")
    put_le(header, 12, 4, config_id, "config_id")
    put_le(header, 16, 4, image_id, "image_id")
    put_le(header, 20, 4, transfer_id, "transfer_id")
    put_le(header, 24, 4, op_seq, "op_seq")

    put_le(header, 28, 2, tile, "tile")
    put_le(header, 30, 2, chunk, "chunk")

    put_le(header, 32, 4, offset, "offset")
    put_le(header, 36, 4, total_bytes, "total_bytes")

    put_le(header, 40, 2, len(payload), "payload_bytes")
    put_le(header, 42, 2, status, "status")

    # Bytes 44-63 are reserved and remain zero.

    return bytes(header)


@dataclass
class NocTransfer:
    """One logical NoC transfer."""

    src_ep: int
    dst_ep: int
    msg_type: int
    transfer_id: int
    header: bytes
    payload: bytes
    gap_cycles: int = 0

    # Filled by monitors
    data_lane: int = -1
    t_accept: int = 0
    t_deliver: int = 0
    hops: int = 0

    def __post_init__(self):

        if not 0 <= self.src_ep <= MAX_ENDPOINT:
            raise ValueError("Invalid source endpoint")

        if not 0 <= self.dst_ep <= MAX_ENDPOINT:
            raise ValueError("Invalid destination endpoint")

        if self.msg_type not in VALID_MSG_TYPES:
            raise ValueError("Invalid message type")

        if not isinstance(self.header, bytes):
            raise TypeError("Header must be bytes")

        if len(self.header) != HEADER_SIZE:
            raise ValueError("Header must be exactly 64 bytes")

        if not isinstance(self.payload, bytes):
            raise TypeError("Payload must be bytes")

        if self.header[4] != self.src_ep:
            raise ValueError("Source endpoint mismatch")

        if self.header[5] != self.dst_ep:
            raise ValueError("Destination endpoint mismatch")

        if self.header[1] != self.msg_type:
            raise ValueError("Message type mismatch")

        if int.from_bytes(self.header[20:24], "little") != self.transfer_id:
            raise ValueError("Transfer ID mismatch")

        if int.from_bytes(self.header[40:42], "little") != len(self.payload):
            raise ValueError("Payload length mismatch")

        if not 0 <= self.gap_cycles <= 0xFFFFFFFF:
            raise ValueError("Invalid gap_cycles")


from transactions.NocTransfer import (
    NocTransfer,
    encode_header,
    MSG_DATA
)

payload = bytes([10, 20, 30, 40])

header = encode_header(
    src_ep=3,
    dst_ep=25,
    msg_type=MSG_DATA,
    buffer_id=0,
    epoch=0,
    config_id=0,
    image_id=0,
    transfer_id=1,
    op_seq=0,
    tile=0,
    chunk=0,
    offset=0,
    total_bytes=4,
    payload=payload,
    status=0,
    first=True,
    last=True
)

transfer = NocTransfer(
    src_ep=3,
    dst_ep=25,
    msg_type=MSG_DATA,
    transfer_id=1,
    header=header,
    payload=payload
)

print(transfer)
print("Header size:", len(transfer.header))
print("Header:", transfer.header.hex(" "))

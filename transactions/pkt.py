from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TrafficClass(Enum):
    NAVIGATION = "NAVIGATION"
    MISSION = "MISSION"
    
@dataclass
class Packet:
    src: int
    dst: int
    payload: bytes
    traffic_class: TrafficClass
    packet_id: Optional[int] = None

    def __post_init__(self):
        # Validate source and destination endpoint IDs
        if not 0 <= self.src <= 75:
            raise ValueError(f"Invalid source endpoint: {self.src}")

        if not 0 <= self.dst <= 75:
            raise ValueError(f"Invalid destination endpoint: {self.dst}")

        if not isinstance(self.payload, bytes):
            raise TypeError("Payload must be bytes")

        if not isinstance(self.traffic_class, TrafficClass):
            raise TypeError("Invalid traffic class")

    def __str__(self):
        return (
            f"Packet(ID={self.packet_id}, "
            f"SRC={self.src}, DST={self.dst}, "
            f"CLASS={self.traffic_class.value}, "
            f"SIZE={len(self.payload)} bytes)"
        )

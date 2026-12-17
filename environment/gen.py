import random

from transactions.packet import Packet, TrafficClass


class PacketGenerator:

    def __init__(self, seed=42):
        self.random = random.Random(seed)
        self.packet_id = 0

        # Valid endpoint IDs: 0 to 75
        self.endpoints = list(range(76))

        self.traffic_classes = [
            TrafficClass.NAVIGATION,
            TrafficClass.MISSION
        ]

    def generate_packet(self):
        # Select source and destination
        src = self.random.choice(self.endpoints)
        dst = self.random.choice(self.endpoints)

        # Select traffic class
        traffic_class = self.random.choice(
            self.traffic_classes
        )

        # Generate random payload size: 1 to 64 bytes
        payload_size = self.random.randint(1, 64)

        # Generate random payload
        payload = bytes(
            self.random.getrandbits(8)
            for _ in range(payload_size)
        )

        # Create Packet Transaction
        packet = Packet(
            src=src,
            dst=dst,
            payload=payload,
            traffic_class=traffic_class,
            packet_id=self.packet_id
        )

        self.packet_id += 1

        return packet

    def generate_packets(self, count):
        if count < 0:
            raise ValueError("Packet count cannot be negative")

        return [
            self.generate_packet()
            for _ in range(count)
        ]

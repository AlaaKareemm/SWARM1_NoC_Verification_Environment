"""SWARM-1 NoC verification configuration for T1-RTR-01 v0.3 Final.

Values in this module come from the frozen v0.3 architecture specification.
RTL-specific signal/port names that are not defined by the specification are
intentionally not guessed here; add them after reviewing the RTL top-level.
"""

from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class NoCConfig:
    """Central configuration shared by sequences, agents and checkers."""

    # ------------------------------------------------------------------
    # 1. Fabric topology
    # Grid router IDs: router_id = 6 * column + row, for 0 <= c < 12,
    # 0 <= r < 6. R72 is the dedicated DMA/Shared-SRAM service router.
    # ------------------------------------------------------------------
    rows: int = 6
    columns: int = 12
    grid_router_count: int = 72
    dma_router_id: int = 72
    total_router_count: int = 73
    logical_endpoint_count: int = 76
    bidirectional_link_pair_count: int = 140

    # ------------------------------------------------------------------
    # 2. Endpoint attachment map
    # EP0..EP71 attach to their same-numbered grid routers.
    # EP72 (Stem) and EP75 (Controller) are off-router bus endpoints.
    # EP73 (Classifier) attaches at R68; EP74 (DMA/SRAM) at R72.
    # ------------------------------------------------------------------
    stem_endpoint_id: int = 72
    classifier_endpoint_id: int = 73
    classifier_router_id: int = 68
    dma_endpoint_id: int = 74
    dma_endpoint_router_id: int = 72
    controller_endpoint_id: int = 75

    # ------------------------------------------------------------------
    # 3. Router radix classes
    # v0.3: R35/R41 radix-6; 11 listed grid routers radix-4;
    # remaining 59 grid routers radix-5; R72 radix-3.
    # ------------------------------------------------------------------
    radix_6_router_ids: tuple[int, ...] = (35, 41)
    radix_4_router_ids: tuple[int, ...] = (
        0, 1, 2, 3, 4, 5,
        66, 67, 69, 70, 71,
    )

    # ------------------------------------------------------------------
    # 4. Virtual channels and traffic classes
    # VC0 = REQUEST/DATA lane 0 Phase 0
    # VC1 = REQUEST/DATA lane 1 Phase 0
    # VC2 = REQUEST/DATA Phase 1 after vertical dateline wrap
    # VC3 = Return-Control Phase 0; VC4 = Return-Control Phase 1
    # VC5..VC7 are illegal in the frozen 5-VC design.
    # ------------------------------------------------------------------
    vc_count: int = 5
    legal_vc_ids: tuple[int, ...] = (0, 1, 2, 3, 4)
    illegal_vc_ids: tuple[int, ...] = (5, 6, 7)

    request_data_lane0_phase0_vc: int = 0
    request_data_lane1_phase0_vc: int = 1
    request_data_phase1_vc: int = 2
    return_control_phase0_vc: int = 3
    return_control_phase1_vc: int = 4

    # ------------------------------------------------------------------
    # 5. Input buffering and credit flow control
    # ------------------------------------------------------------------
    fifo_depth_flits_per_vc: int = 8
    initial_credits_per_vc: int = 8
    max_credits_per_vc: int = 8

    # ------------------------------------------------------------------
    # 6. Flit and link wire format
    # Forward bundle is 157 bits; flit_valid is a separate 1-bit signal.
    # Reverse credit interface is 4 bits: credit_valid + credit_vc[2:0].
    # Field positions are inclusive (MSB, LSB).
    # ------------------------------------------------------------------
    flit_data_width_bits: int = 128
    flit_valid_width_bits: int = 1
    forward_bundle_width_bits: int = 157
    reverse_credit_width_bits: int = 4
    credit_vc_width_bits: int = 3
    credit_valid_width_bits: int = 1

    forward_field_positions: ClassVar[tuple[tuple[str, int, int], ...]] = (
        ("dst_ep", 156, 149),
        ("vc_id", 148, 146),
        ("head", 145, 145),
        ("tail", 144, 144),
        ("keep", 143, 128),
        ("data", 127, 0),
    )

    # ------------------------------------------------------------------
    # 7. Header and packetization
    # Header is 512 bits = 64 bytes = four 16-byte header flits.
    # ------------------------------------------------------------------
    header_size_bytes: int = 64
    header_size_bits: int = 512
    header_flit_count: int = 4
    min_data_payload_bytes: int = 1
    max_data_payload_bytes: int = 256

    # ------------------------------------------------------------------
    # 8. Link latency and routing topology constants
    # Ordinary links: 1 cycle; vertical wrap links: 3 cycles.
    # X is minimal mesh routing (no horizontal wrap); Y is a vertical ring.
    # R72 chooses R35 for destination columns 0..5 and R41 for 6..11.
    # ------------------------------------------------------------------
    ordinary_link_latency_cycles: int = 1
    vertical_wrap_latency_cycles: int = 3
    vertical_wrap_rows: tuple[int, int] = (0, 5)
    horizontal_wrap_enabled: bool = False
    routing_order: str = "horizontal_then_vertical"
    r72_west_uplink_router_id: int = 35
    r72_east_uplink_router_id: int = 41
    r72_west_column_range: tuple[int, int] = (0, 5)
    r72_east_column_range: tuple[int, int] = (6, 11)

    # ------------------------------------------------------------------
    # 9. Clock domains and reset names from v0.3
    # clk_noc: grid and most endpoints; clk_dma: R72, EP74 and SRAM side.
    # ------------------------------------------------------------------
    noc_clock_name: str = "clk_noc"
    dma_clock_name: str = "clk_dma"
    noc_clock_nominal_mhz: int = 1000
    dma_clock_sweep_mhz: tuple[int, ...] = (333, 500, 667, 1000, 1133)
    noc_reset_name: str = "rst_noc_n"
    dma_reset_name: str = "rst_dma_n"
    reset_active_low: bool = True

    # ------------------------------------------------------------------
    # 10. Service buses
    # ------------------------------------------------------------------
    service_bus_width_bits: int = 128
    stem_bus_name: str = "stem_col0_bus"
    sram_bus_name: str = "sram_p2p_bus"
    controller_bus_name: str = "ctrl_global_bus"

    def __post_init__(self) -> None:
        """Catch accidental inconsistencies in this frozen baseline config."""
        # Fabric dimensions and router counts.
        if self.grid_router_count != self.rows * self.columns:
            raise ValueError("grid_router_count must equal rows * columns")

        if self.total_router_count != self.grid_router_count + 1:
            raise ValueError("v0.3 has the grid routers plus dedicated R72")

        # v0.3 uses five VCs, each with eight FIFO slots and eight initial credits.
        if not (
            self.fifo_depth_flits_per_vc
            == self.initial_credits_per_vc
            == self.max_credits_per_vc
            == 8
        ):
            raise ValueError("v0.3 requires FIFO depth and credits to equal 8")

        if self.vc_count != len(self.legal_vc_ids):
            raise ValueError("vc_count does not match legal_vc_ids")

        if self.legal_vc_ids != (0, 1, 2, 3, 4):
            raise ValueError("v0.3 legal VCs must be 0..4")

        if self.illegal_vc_ids != (5, 6, 7):
            raise ValueError("v0.3 illegal VCs must be 5, 6, 7")

        if self.vc_count * self.fifo_depth_flits_per_vc != 40:
            raise ValueError("v0.3 requires 40 FIFO slots per input")

        # Check both the total bundle width and exact contiguous bit coverage.
        calculated_bundle_width = sum(
            msb - lsb + 1
            for _, msb, lsb in self.forward_field_positions
        )
        if calculated_bundle_width != self.forward_bundle_width_bits:
            raise ValueError("Forward bundle field widths do not sum to 157 bits")

        sorted_fields = sorted(
            self.forward_field_positions,
            key=lambda field: field[2],  # Sort by LSB, from bit 0 upward.
        )
        expected_lsb = 0

        for field_name, msb, lsb in sorted_fields:
            if msb < lsb or lsb != expected_lsb:
                raise ValueError(
                    f"Invalid, overlapping or missing bit positions for field: {field_name}"
                )
            expected_lsb = msb + 1

        if expected_lsb != self.forward_bundle_width_bits:
            raise ValueError("Forward bundle bit positions are incomplete")

        # Flit and header size consistency.
        if self.flit_data_width_bits % 8 != 0:
            raise ValueError("Flit data width must be byte-aligned")

        if self.header_size_bytes * 8 != self.header_size_bits:
            raise ValueError("Header size in bytes and bits is inconsistent")

        if self.header_size_bytes != self.header_flit_count * self.flit_data_bytes:
            raise ValueError("Header must serialize into the configured number of flits")

    @property
    def fifo_slots_per_input(self) -> int:
        """Total slots across all VCs on one active input."""
        return self.vc_count * self.fifo_depth_flits_per_vc

    @property
    def flit_data_bytes(self) -> int:
        """Number of data bytes carried by one flit."""
        return self.flit_data_width_bits // 8

    @property
    def service_bus_names(self) -> tuple[str, str, str]:
        """Return the names of the three dedicated service buses."""
        return (
            self.stem_bus_name,
            self.sram_bus_name,
            self.controller_bus_name,
        )

    def get_grid_router_id(self, column: int, row: int) -> int:
        """Return R(6*column + row) for a grid coordinate."""
        if not 0 <= column < self.columns:
            raise ValueError(f"column must be in range 0..{self.columns - 1}")
        if not 0 <= row < self.rows:
            raise ValueError(f"row must be in range 0..{self.rows - 1}")
        return self.rows * column + row

    def get_endpoint_router_id(self, endpoint_id: int) -> int | None:
        """Return attached router ID; None means the endpoint is off-router."""
        if 0 <= endpoint_id < self.grid_router_count:
            return endpoint_id
        if endpoint_id == self.classifier_endpoint_id:
            return self.classifier_router_id
        if endpoint_id == self.dma_endpoint_id:
            return self.dma_endpoint_router_id
        if endpoint_id in (self.stem_endpoint_id, self.controller_endpoint_id):
            return None
        raise ValueError(f"Invalid endpoint ID: {endpoint_id}")

    def get_router_radix(self, router_id: int) -> int:
        """Return the frozen radix for a router ID."""
        if router_id == self.dma_router_id:
            return 3
        if router_id in self.radix_6_router_ids:
            return 6
        if router_id in self.radix_4_router_ids:
            return 4
        if 0 <= router_id < self.grid_router_count:
            return 5
        raise ValueError(f"Invalid router ID: {router_id}")

    def get_r72_uplink_for_column(self, destination_column: int) -> int:
        """Return R35 for columns 0..5, or R41 for columns 6..11."""
        if (
            self.r72_west_column_range[0]
            <= destination_column
            <= self.r72_west_column_range[1]
        ):
            return self.r72_west_uplink_router_id

        if (
            self.r72_east_column_range[0]
            <= destination_column
            <= self.r72_east_column_range[1]
        ):
            return self.r72_east_uplink_router_id

        raise ValueError(f"Invalid destination column: {destination_column}")

    def is_valid_vc(self, vc_id: int) -> bool:
        """Return True only for the v0.3 legal VC IDs 0..4."""
        return vc_id in self.legal_vc_ids


if __name__ == "__main__":
    config = NoCConfig()

    print("NoC CONFIGURATION: PASS")
    print(f"Grid routers: {config.grid_router_count}")
    print(f"Total routers: {config.total_router_count}")
    print(
        f"VCs: {config.vc_count}, "
        f"FIFO depth/VC: {config.fifo_depth_flits_per_vc}"
    )
    print(f"Slots/input: {config.fifo_slots_per_input}")
    print(
        f"Flit data: {config.flit_data_width_bits} bits "
        f"({config.flit_data_bytes} bytes)"
    )
    print(f"Forward bundle: {config.forward_bundle_width_bits} bits")
    print(f"R72 destination column 2 uses R{config.get_r72_uplink_for_column(2)}")
    print(f"R72 destination column 9 uses R{config.get_r72_uplink_for_column(9)}")

# SWARM-1 NoC Verification Environment

A Python-based **Network-on-Chip (NoC) Verification Environment** for the SWARM-1 architecture, following a UVM-style verification structure using **Cocotb** and **pyuvm**, with **QuestaSim** as the HDL simulation platform.

This project focuses exclusively on the functional verification of the SWARM-1 NoC router and its communication behavior against the frozen architectural specification.

## 1. Project Overview

The SWARM-1 NoC is based on a 6 × 12 Vertical-Sided Torus network, augmented with a dedicated DMA/Shared-SRAM service router.

The verification environment is designed to provide a modular and reusable testbench architecture that enables systematic verification of the NoC through directed tests, constrained-random testing, reference-model-based checking, assertions, and functional coverage.

## 2. Architecture Specifications

| Parameter | Specification |
|---|---|
| Grid Dimensions | 6 Rows × 12 Columns |
| Grid Routers | 72 |
| Dedicated DMA Router | R72 |
| Total Routers | 73 |
| Logical Endpoints | 76 |
| Bidirectional Link Pairs | 140 |
| Virtual Channels | 5 per input |
| FIFO Depth | 8 Flits per VC |
| Total FIFO Slots | 40 per input |
| Flit Data Width | 128 bits |
| Forward Bundle | 157 bits + `flit_valid` |
| Reverse Credit Interface | 4 bits |
| Routing Algorithm | Horizontal-then-Vertical DOR |
| Link Latency | 1 cycle ordinary / 3 cycles vertical wrap |

## 3. Verification Methodology and Tools

The environment follows a UVM-style architecture implemented in Python.

| Technology | Role |
|---|---|
| Python | Main verification programming language |
| Cocotb | HDL testbench integration and DUT interaction |
| pyuvm | UVM-style verification components and methodology |
| QuestaSim | RTL simulation and waveform analysis |
| Git / GitHub | Version control and team collaboration |

**Cocotb** provides the interface between the Python testbench and the HDL design, while **pyuvm** provides UVM-style components and testbench organization.

## 4. Verification Environment Architecture

The verification environment is organized around reusable verification components:

- **Test:** Configures and executes verification scenarios.
- **Environment (ENV):** Integrates and connects the verification components.
- **Agent:** Encapsulates interface-level verification components.
- **Sequencer:** Controls the generation and execution of transactions.
- **Driver:** Drives generated transactions onto the DUT interface.
- **Monitor:** Observes DUT interface activity and collects transactions.
- **Scoreboard:** Compares actual DUT behavior against expected results.
- **Reference Model:** Predicts expected routing and functional behavior.
- **Assertions:** Check protocol and design requirements.
- **Functional Coverage:** Measures verification scenario coverage.

## 5. Project Structure

```text
SWARM1_NoC_Verification_Environment/
│
├── config/
│   ├── noc_config.py
│   └── test_noc_config.py
│
├── transactions/
│   ├── flit_item.py
│   └── noc_transfer.py
│
├── environment/
│
├── tests/
│
├── sequences/
│
├── assertions/
│
├── reference_model/
│
├── coverage/
│
└── README.md
```

## 6. Verification Scope

The environment addresses the following verification areas:

### Packetization and Framing
- Header serialization into four 16-byte flits.
- Payload packetization and boundary-length testing.
- Correct `keep`, `head`, and `tail` handling.
- Destination field consistency.

### Routing and Topology
- Deterministic horizontal-then-vertical routing.
- Endpoint-to-router mapping.
- R72 dual-uplink column-split routing.
- Vertical dateline transitions.

### Virtual Channels and Flow Control
- Legal and illegal VC handling.
- REQUEST/DATA and Return-Control isolation.
- FIFO operation and credit conservation.
- Backpressure and concurrent traffic handling.

### Timing and Arbitration
- Ordinary and vertical-wrap link latency.
- Virtual-channel allocation.
- Switch allocation and arbitration fairness.
- Packet ordering and resource release.

### Reset and Clock Domain Crossing
- Independent clock-domain operation.
- Asynchronous FIFO behavior.
- Different clock-frequency ratios.
- Reset, warm recovery, and credit reinitialization.

## 7. Reference Specification

**T1-RTR-01 — SWARM-1 NoC Router Specification, Revision 0.3 (Final Architecture Freeze), 16 December 2026.**

The frozen v0.3 specification serves as the primary architectural reference for the verification environment.

---

**Project:** SWARM-1 NoC Verification Environment  
**Methodology:** UVM-style Verification using Python

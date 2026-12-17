# SWARM-1 NoC Verification Environment

**A Python-based verification environment for the SWARM-1 Network-on-Chip (NoC), built using Cocotb and pyuvm with QuestaSim.**

## About

This project focuses on the functional verification of the SWARM-1 NoC architecture.

The verification environment follows a UVM-style architecture, providing a modular and reusable testbench for testing router functionality, communication protocols, and network behavior.

## NoC Architecture

The SWARM-1 architecture consists of:

- 6 × 12 Vertical-Sided Torus topology.
- 72 grid routers and one dedicated DMA router (R72).
- 76 logical endpoints.
- 5 Virtual Channels per input.
- 8-flit FIFO depth per Virtual Channel.
- 128-bit flit data width.
- Deterministic Horizontal-then-Vertical routing (DOR).
- Credit-based flow control.

## Verification Features

- **Packet and Flit Verification:** Header serialization, payload handling, framing, and byte-valid masks.
- **Routing Verification:** Destination selection, endpoint mapping, and dual-uplink routing.
- **Virtual Channel Verification:** VC allocation, traffic-class isolation, and dateline transitions.
- **Flow Control Verification:** FIFO management, credit tracking, and backpressure.
- **Arbitration Verification:** VC allocation, switch allocation, and fairness.
- **Timing Verification:** Link latency and packet transfer timing.
- **CDC Verification:** Asynchronous clock-domain communication and reset behavior.
- **Functional Coverage:** Measuring verification scenario coverage.

## Verification Architecture

The environment follows a UVM-style structure implemented in Python.

- **Test:** Defines and executes test scenarios.
- **Environment:** Integrates verification components.
- **Agent:** Groups interface-level components.
- **Sequencer:** Controls transaction generation.
- **Driver:** Drives stimulus to the DUT.
- **Monitor:** Observes DUT signals and collects transactions.
- **Scoreboard:** Compares actual results with expected results.
- **Reference Model:** Predicts expected NoC behavior.
- **Assertions and Coverage:** Check design rules and measure coverage.

## Tools & Technologies

- Python
- Cocotb
- pyuvm
- QuestaSim
- Git & GitHub

## Project Structure

```text
SWARM1_NoC_Verification_Environment/
│
├── config/
├── environment/
├── transactions/
├── tests/
├── assertions/
├── sequences/
├── reference_model/
└── README.md
```

## Specification

The verification environment is based on:

**T1-RTR-01 – SWARM-1 NoC Router Specification, Revision 0.3**

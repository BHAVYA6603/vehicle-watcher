# Vehicle Watcher — GSM and GPS Theft Alert System

> **Project Domain:** Automotive Security & Embedded Hardware Systems (Verilog HDL + IoT Tracking)

**Vehicle Watcher** is a real-time vehicle security, anti-theft alerting, and remote immobilization system combining a **Verilog HDL hardware security controller** (`rtl/`), **GPS NMEA tracking**, **GSM SMS alerting**, a **Python HTTP + SQLite tracking server**, and a **web monitoring console**. When unauthorized movement, vibration, or ignition tampering is detected, the hardware controller triggers a theft alert, drives the GSM UART transmitter, and supports passkey-protected remote engine immobilization.

---

## System Architecture

```mermaid
flowchart LR
    VIB["Vibration & Access Sensors"] --> RTL["Verilog Security Controller (tamper_detector + immobilizer_fsm)"]
    GPS["GPS Receiver (NMEA)"] --> RTL
    RTL --> RELAY["Engine Immobilizer Relay"]
    RTL <-->|UART TX| GSM["GSM Modem (SIM800L / SMS)"]
    GSM -->|SMS Theft Alert + Map Link| OWNER["Owner Mobile Phone"]
    GSM <-->|Telemetry & Lock Commands| SRV["Tracking Server (HTTP + SQLite)"]
    SRV <--> UI["Web & Mobile Tracking Console"]
```

---

## Repository Structure

```text
vehicle-watcher/
├── README.md
├── .gitignore
├── docs/
│   ├── PROJECT_DETAILS.md           # Abstract, literature survey, methodology, conclusion, references
│   └── HARDWARE_AND_WIRING.md       # Verilog HDL ports, GPS, GSM, sensor, and relay wiring reference
├── rtl/
│   ├── tamper_detector.v            # Rising-edge vibration & unauthorized access tamper detector
│   ├── immobilizer_fsm.v            # 16-bit passkey-verified LOCK / UNLOCK / LOCATE FSM
│   ├── gsm_alert_uart.v             # 9600-baud UART TX alert dispatcher to GSM modem
│   └── vehicle_watcher_top.v        # Top-level Verilog HDL controller
├── tb/
│   └── vehicle_watcher_tb.v         # Verilog simulation testbench
├── tracker/
│   ├── __init__.py
│   ├── nmea.py                      # NMEA sentence parser, SMS alert builder, and command verifier
│   ├── server.py                    # HTTP + SQLite tracking & remote immobilization server
│   └── static/
│       ├── index.html               # Vehicle status, alert log, and remote lock/unlock console
│       ├── styles.css
│       └── app.js
└── tests/
    └── test_vehicle_watcher.py      # Automated tests for GPS parsing, alerts, and server API
```

---

## Quickstart

### 1. Run Automated Verification Tests (Python 3.10+)

```powershell
python -m unittest discover -s tests -v
```

### 2. Launch the Tracking & Remote Immobilization Console

```powershell
python -m tracker.server --port 8081
```

Open `http://127.0.0.1:8081` to view GPS coordinates, simulate tampering/theft events, inspect SMS alert payloads, and toggle remote engine immobilization.

### 3. Simulate / Synthesize Verilog HDL

Load all files in `rtl/` and `tb/vehicle_watcher_tb.v` into Xilinx Vivado, ModelSim, or Icarus Verilog.

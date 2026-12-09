# Vehicle Watcher — Hardware Components & Wiring

## Hardware Bill of Materials

| Component | Purpose |
| :--- | :--- |
| FPGA / Hardware Controller (`rtl/vehicle_watcher_top.v`) | Tamper detection, passkey immobilizer FSM, and GSM UART TX |
| GPS Module (NEO-6M) | Real-time NMEA latitude, longitude, and speed |
| GSM Module (SIM800L / SIM900) | SMS theft alerts and cellular telemetry |
| Vibration Sensor (SW-420) | Detects break-in impact or towing vibration |
| Ignition / Door Access Sensor | Detects unauthorized door opening or hot-wiring |
| 5V Opto-Isolated Relay Module | Cuts off fuel/ignition starter circuit during immobilization |
| 12V-to-5V Buck + Backup Cell | Keeps security unit powered during battery tampering |

## Verilog Top-Level Port Mapping (`rtl/vehicle_watcher_top.v`)

| Signal | Width | Direction | Function |
| :--- | :--- | :--- | :--- |
| `clk` / `rst` | 1 bit | Input | System clock and synchronous reset |
| `armed` | 1 bit | Input | Enables tamper monitoring when vehicle is parked |
| `vibration_sensor` | 1 bit | Input | Shock/vibration detector (`SW-420`) |
| `access_tamper` | 1 bit | Input | Unauthorized door/ignition tamper switch |
| `gps_fix_valid` | 1 bit | Input | Valid GPS lock indicator |
| `cmd_valid` / `cmd_op` / `rx_passkey` | 1 / 2 / 16 bits | Input | Remote LOCK (`01`), UNLOCK (`10`), LOCATE (`11`) + 16-bit passkey |
| `immobilizer_relay` | 1 bit | Output | `1` = engine cutoff active |
| `theft_alert` / `alert_code` | 1 / 2 bits | Output | Tamper pulse + code (`01` vibration, `10` unauthorized access) |
| `gsm_tx` / `gsm_tx_busy` | 1 bit | Output | 9600-baud UART status output to GSM modem |

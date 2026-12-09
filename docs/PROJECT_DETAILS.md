# Vehicle Watcher: GSM and GPS Theft Alert — Project Details

## 1. Abstract

Rising automotive theft highlights the need for dependable, real-time vehicle security. **Vehicle Watcher** integrates a **Global Positioning System (GPS)** receiver for precise location tracking and a **Global System for Mobile Communication (GSM)** module for immediate owner notifications and server telemetry. A central microcontroller monitors vibration and unauthorized-access sensors; upon detecting a potential theft attempt, it dispatches an SMS containing the vehicle's live GPS coordinates and supports remote engine immobilization until owner authorization is restored.

---

## 2. Introduction

Conventional central locking mechanisms cannot provide complete protection or live visibility once a break-in occurs. A GSM- and GPS-enabled Vehicle Tracking System (VTS) bridges this gap by combining continuous outdoor satellite positioning with cellular alerting. When tampering or unauthorized movement is sensed, the system notifies the owner directly via SMS and server alerts, and can disable engine restart unless unlocked with the owner's passkey.

---

## 3. Literature Survey

1. **ARM7 Theft Control & Accident Detection** — Combines ARM7 microcontroller, GPS, GSM, and accelerometer sensors to detect accidents, track position, and prevent theft [1].
2. **Hybrid GPS-GSM Localization** — Pairs GPS for outdoor positioning with GSM cell localization for continuous tracking across environments [2].
3. **RFID, GPS, and GSM Vehicle Tracing** — Integrates RFID authentication with GPS tracking and GSM communication for fleet and employee security [3].
4. **Real-Time Vehicle Locking & Tracking** — Uses GSM communication and GPS tracking for real-time anti-theft immobilization [4].
5. **ARM7 Smart Car Security System** — Uses an ARM7 controller, GPS, GSM, and tamper sensors against unauthorized access [5].
6. **GSM/GPS Anti-Theft Module** — Combines unauthorized access detection with GPS coordinates delivered over GSM [6][7].
7. **Microcontroller Anti-Theft with SMS Feedback** — Implements bidirectional GSM SMS alerting and status feedback via a microcontroller [8].

---

## 4. Proposed Work & Architecture

The system is organized into three layers:

1. **Vehicle Unit:**
   - **GPS Module:** Streams NMEA location fixes (latitude, longitude, speed, fix validity).
   - **GSM Module:** Sends SMS alerts to the owner and relays telemetry to the backend server.
   - **Microcontroller:** Reads vibration/shock and door/ignition tamper sensors, formats alerts, and controls the engine immobilization relay.
   - **Power Supply:** Automotive DC step-down regulator with backup battery support.
2. **Backend Server:** Receives GPS/tamper events, logs theft alerts, and queues authorized remote lock/unlock commands.
3. **Owner Mobile / Web Application:** Displays real-time vehicle location, theft notifications, and remote engine immobilization controls.

### Implementation Phases
1. Design and assemble the hardware unit (GPS, GSM, microcontroller, tamper sensors, relay).
2. Build embedded firmware, backend server, and monitoring interface.
3. Integrate hardware and software modules and run end-to-end tests.
4. Install and calibrate inside the target vehicle.
5. Maintain and update alert/tracking rules for reliable field operation.

---

## 5. Results, Discussion & Conclusion

Combining GPS tracking, GSM SMS alerts, and passkey-protected remote immobilization provides fast theft detection, continuous location visibility, and actionable recovery control in an affordable, user-friendly package.

---

## 6. References

1. M. S. Joshi and D. V. Mahajan, "ARM 7 based theft control, accident detection and vehicle positioning system," *IJITEE*, vol. 4, no. 2, pp. 29–31, July 2014.
2. M. A. A. Khader, "Hybrid GPS-GSM localization of automobile tracking system," *IJCSIT*, vol. 3, no. 6, pp. 75–85, Dec. 2022.
3. S. S. Peth Akar, N. Srivastava, and S. D. Suryanshu, "RFID, GPS and GSM based vehicle tracing and employee security system," *IJARCSEE*, vol. 1, no. 10, pp. 91–96, Dec. 2012.
4. P. P. Wankhade and S. O. Dahod, "Real time vehicle locking and tracking system using GSM and GPS technology—an anti-theft system," *IJTES*, vol. 2, no. 3, pp. 272–275, March 2022.
5. J. R. Shaikh and S. M. Kate, "ARM7 based smart car security system," *IJETT*.
6. J. M. Hu, J. Li, and G. H. Li, "Automobile anti-theft system based on GSM and GPS module," *5th Int. Conf. on Intelligent Networks and Intelligent Systems*, Tianjin, China, Nov. 2012.
7. N. Kaushik, M. Varadkar, P. Parab, and K. Nadkarni, "Anti-theft vehicle security system," *IJSRD*, vol. 1, no. 12, pp. 2845–2848, March 2020.
8. V. M. Ibrahim and A. A. Victor, "Microcontroller based anti-theft security system using GSM networks with text message as feedback," *IJERD*, vol. 2, no. 10, pp. 18–22, Aug. 2012.
9. B. G. Nagaraja, R. Rayappa, M. Mahesh, C. M. Patil, and T. C. Manjunath, "Design and development of a GSM based vehicle theft control system," *Int. Conf. on Advanced Computer Control*, Singapore, Jan. 2009.
10. M. A. A. Rashed, O. A. Oumar, and D. Singh, "A real time GSM/GPS based tracking system based on GSM mobile phone," *IEEE Journal on Signals and Telecommunication*, vol. 3, no. 1, pp. 65–68, March 2014.

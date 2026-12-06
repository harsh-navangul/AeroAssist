---
doc_id: DEMO-QRH-B
title: Quick Reference Handbook (Demo)
aircraft: A320neo
revision: 03
status: current
---
DEMO DOCUMENT - FICTIONAL - NOT FOR OPERATIONAL USE
SYNTHETIC VALUES: every limit, time, speed and pressure in this document is invented for
simulation and is not manufacturer data.

## §4 Engine Vibration (Abnormal)
Page: 4-1
DEMO-QRH-B Rev 03 (current) - Section 4: Engine Vibration (Abnormal)

Applicability: Meridian Airways A320neo fleet.

1. Monitor ECAM engine vibration indications (VIB N1/N2) for the affected engine.
2. If VIB N1 exceeds 5.0 units or VIB N2 exceeds 7.0 units, reduce thrust on affected engine (e.g., ENG 2) to idle.
3. If vibration persists above 5.0 units (N1) or 7.0 units (N2) for more than 60 seconds, shut down the affected engine.
4. Refer to ECAM for ENG 2 SHUTDOWN checklist.
5. Avoid icing conditions and maintain speed below 280 knots.
6. Notify ATC of precautionary drift-down if flight level cannot be maintained.

Notes: This is a fictional procedure for Meridian Airways training simulation only; all values are synthetic. Do not use for actual flight operations.

## §5 Smoke or Fumes
Page: 5-1
Applicability: Meridian Airways A320neo fleet.
1. Crew Oxygen Masks..........ON / 100% / EMER
2. Interphone Communications..........ESTABLISH
3. ECAM Smoke Page..........MONITOR
4. If source is ENG 2: Thrust Lever 2..........REDUCE TO 40% N1
5. If N2 remains above 70% or smoke increases: ENG 2 Master..........OFF
6. Main Cabin Ventilation Fans..........OFF
7. Initiate diversion to nearest suitable airport.
Notes: This is a fictional procedure for software testing; all values are synthetic. Do not use in actual flight.

## §6 Hydraulic Low Pressure
Page: 6-1
Applicability: Meridian Airways A320neo fleet equipped with engine-driven hydraulic pumps.

1. If ECAM warning HYD G SYS LO PR is triggered, reduce N1 on ENG 2 to 60%.
2. Monitor N2 on the affected engine and verify pressure drops below 1,500 PSI.
3. Set the ENG 2 PUMP switch to OFF.
4. Cross-feed fuel if fuel imbalance exceeds 500 kg during the descent phase.
5. If pressure does not recover within 120 seconds, initiate manual gravity gear extension.
6. Confirm ECAM status displays HYD G SYS LO PR and notify dispatch via ACARS.

Notes: This procedure is for simulation testing only; all values are synthetic and do not reflect actual Airbus operations.


## §7 Rudder Failure or Jam
Page: 7-1
Applicability: Meridian Airways A320neo fleet.

1. Confirm the ECAM message F/CTL RUDDER FAULT or the rudder jam indication.
2. Keep the wings level with aileron and limit rudder pedal inputs to 25% of full travel.
3. If sideslip exceeds 5 degrees, disengage the autopilot and fly manually.
4. Reduce speed and maintain below 250 knots; avoid abrupt maneuvers.
5. Declare an emergency and request a priority landing at the nearest suitable airport.
6. Plan a landing with flaps at CONF 3 and a crosswind limit of 15 knots.
7. After touchdown, use differential braking and nosewheel steering to hold the runway centerline.
Notes: This is a fictional procedure for software testing; all values are synthetic. Do not use in actual flight.

## §8 Landing Gear Failure
Page: 8-1
Applicability: Meridian Airways A320neo fleet.

1. If the gear fails to extend, recycle the landing gear lever UP, wait 10 seconds, then select DOWN.
2. Check the ECAM WHEEL page for gear status indications.
3. If three green lights are not displayed after 30 seconds, reduce speed below 200 knots.
4. Turn the GRAVITY GEAR EXTN handle clockwise for 3 turns.
5. Request a low pass at 500 feet so the tower can inspect the gear visually.
6. If the gear is still unsafe, brief the cabin crew for an emergency landing.
7. Land on the longest available runway with flaps at CONF FULL.
Notes: This is a fictional procedure for software testing; all values are synthetic. Do not use in actual flight.

## §9 Electrical Emergency (AC Bus Failure)
Page: 9-1
Applicability: Meridian Airways A320neo fleet.

1. Confirm the ECAM message ELEC AC BUS 1 FAULT.
2. Set the BUS TIE pushbutton to AUTO.
3. Reset GEN 1 once: set it to OFF for 3 seconds, then back to ON.
4. If power is not restored, start the APU and set the APU GEN pushbutton to ON.
5. Set the GALLEY pushbutton to OFF to shed non-essential loads.
6. Monitor battery voltage and keep it above 25.5 volts.
7. Land at the nearest suitable airport and expect manual braking.
Notes: This is a fictional procedure for software testing; all values are synthetic. Do not use in actual flight.

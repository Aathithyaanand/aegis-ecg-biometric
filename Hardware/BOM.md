# Bill of Materials (BOM) — A.E.G.I.S. v1 Prototype

## Components

| Component | Qty | Specification / Notes | Role |
| :--- | :---: | :--- | :--- |
| Arduino Uno (R3 or compatible) | 1 | ATmega328P, 5 V logic, 10-bit ADC | Samples analog ECG signal and streams readings over USB serial |
| AD8232 Single-Lead ECG Module | 1 | Integrated instrumentation amp & AFE (3.3 V) | Captures and amplifies micro-volt cardiac signals |
| ACR Copper Pipe Electrodes | 2–3 | Polished bare copper *(adjust qty to match build)* | Reusable dry-electrode hand contacts (includes separated active RLD setup) |
| 3-Lead Sensor Cable & Jumper Wires | 1 set | RA / LA / RL leads + jumper wires | Connects electrodes to AD8232 and AD8232 to Arduino Uno |
| USB Type-A to Type-B Cable | 1 | Standard Arduino Uno data cable | Serial link to host PC for DSP and authentication |

## AD8232 to Arduino Uno Wiring

> Verify the exact digital pin assignments inside `Firmware/aegis_adc_sample.ino` before replicating.

| AD8232 Pin | Arduino Uno Pin | Purpose |
| :--- | :--- | :--- |
| `GND` | `GND` | Common ground |
| `3.3V` | `3.3V` | Regulated sensor power (do **not** connect to 5 V) |
| `OUTPUT` | `A0` | Analog ECG signal into ADC |
| `LO-` | `D11` *(verify in `.ino`)* | Leads-off detection (-) |
| `LO+` | `D10` *(verify in `.ino`)* | Leads-off detection (+) |
| `SDN` | Unconnected *(or verify)* | Optional shutdown control |

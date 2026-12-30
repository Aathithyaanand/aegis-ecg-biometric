# A.E.G.I.S. — ECG Biometric Authentication System

A localized, edge-computing biometric authentication prototype that uses the human electrocardiogram (ECG) as a non-replicable biological key. Built with reusable ACR copper dry-electrodes, an AD8232 biosensor, an Arduino Uno ADC sampler, and a Python DSP/authentication interface—removing reliance on disposable wet gel patches (Ag/AgCl) and cloud storage.

> **Demo Video:** [Watch A.E.G.I.S. Live Demo (`Assets/demo-video.mp4`)](Assets/demo-video.mp4)

---

## System Architecture

![A.E.G.I.S. System Block Diagram](Docs/block_diagram.png)

**Pipeline:** `3-Lead ACR Copper Dry-Electrodes` → `AD8232 Biosensor` → `Arduino Uno ADC (Serial)` → `2nd-Order Butterworth Bandpass Filter (0.5–40 Hz)` → `Liveness Check (Std. Dev.)` → `Pearson Correlation Matching` → `Access Control & Local Logs`

---

## Key Engineering Highlights

* **Reusable Dry-Electrode Interface:** Replaces disposable clinical Ag/AgCl wet patches with polished ACR copper dry-electrodes using a separated Active Right Leg Drive (RLD) configuration.
* **Digital Signal Processing:** Implements a 2nd-order Butterworth bandpass filter (`0.5 Hz–40 Hz`) in Python to isolate the QRS complex from `50 Hz` AC mains interference and baseline drift.
* **Intrinsic Liveness Detection:** Monitors signal standard deviation to reject flatlines or non-living inputs during authentication.
* **Role-Based Enrollment:** Separates standard user and manager enrollment workflows (`Main_Enroll.py` and `Manager_Enroll.py`).
* **Local Template Privacy:** Stores biometric templates locally as `.npy` files rather than transmitting raw cardiac waveforms to external cloud servers. (Real biometric templates are excluded from this repository via `.gitignore`.)

---

## Repository Structure

```text
aegis-ecg-biometric/
├── Assets/
│   ├── Access_Logs.csv                              # Sample access audit log
│   ├── demo-video.mp4                               # Live prototype demo recording
│   ├── gripping_copper _electrode.png               # Copper dry-electrode grip setup
│   ├── gui_demo.png                                 # Python GUI output screenshot
│   ├── hardware_prototype.png                       # Complete hardware prototype
│   └── separated_Active_Right_Leg_Drive (RLD).png   # Separated RLD electrode layout
├── Docs/
│   └── Block_diagram.png                            # System block diagram
├── Firmware/
│   └── aegis_adc_sample.ino                         # Arduino Uno ADC serial sampling sketch
├── Hardware/
│   ├── AD8232.jpg                                   # AD8232 sensor reference image
│   ├── Arduino.jpg                                  # Arduino Uno reference image
│   ├── copper electrode.webp                        # Copper pipe electrode reference image
│   └── BOM.md                                       # Bill of materials & wiring pinout
├── Software/
│   ├── AEGIS_Main_OS.py                             # Main filtering, liveness & auth GUI
│   ├── Main_Enroll.py                               # User biometric enrollment script
│   ├── Manager_Enroll.py                            # Manager biometric enrollment script
│   └── requirements.txt                             # Python dependencies
├── .gitignore                                       # Excludes .npy templates & cache files
└── README.md
```

---

## Hardware Prototype & Visuals

| Prototype Setup | Copper Dry-Electrode Grip |
| :---: | :---: |
| ![Hardware Prototype](Assets/hardware_prototype.png) | ![Gripping Copper Electrode](Assets/gripping_copper%20_electrode.png) |

| Separated Active RLD Configuration | Admin Enrollment GUI |
| :---: | :---: |
| ![Separated Active Right Leg Drive](Assets/separated_Active_Right_Leg_Drive%20%28RLD%29.png) | ![GUI Demo](Assets/gui_demo.png) |

See [Hardware/BOM.md](Hardware/BOM.md) for the component list and pin-to-pin wiring reference, and [Assets/Access_Logs.csv](Assets/Access_Logs.csv) for sample access log formatting.

---

## Getting Started (v1 Prototype)

OS Requirement: Windows (uses Python's built-in winsound module for audio alerts)

1. **Wire the hardware** according to [Hardware/BOM.md](Hardware/BOM.md) (power the AD8232 strictly from `3.3V`).
2. **Flash the firmware:** Open `Firmware/aegis_adc_sample.ino` in the Arduino IDE, select your Arduino Uno board and COM port, and upload.
3. **Install Python dependencies:**
   ```bash
   cd Software
   pip install -r requirements.txt
   ```
4. **Verify COM port & file paths** inside `Software/Main_Enroll.py`, `Software/Manager_Enroll.py`, and `Software/AEGIS_Main_OS.py` to match your system.
5. **Enroll & run:** Run `Main_Enroll.py` / `Manager_Enroll.py` to create local biometric templates, then launch `AEGIS_Main_OS.py` for live authentication.

---

## Known Limitations (v1) & Planned v2 Roadmap

* **Electrode Oxidation & Impedance:** Bare copper oxidizes with sweat and skin oils and has higher contact impedance than wet gel patches → *Planned:* Replace with fixed **316L medical-grade stainless steel** (or nickel-plated) ergonomic handles/palm pads and a clinical-grade **MAX30003** AFE.
* **Heart-Rate Shift Sensitivity:** Strict point-by-point Pearson Correlation can raise false rejections when heart rate fluctuates → *Planned:* Upgrade matching to **Dynamic Time Warping (DTW)** in C++/TinyML.
* **Host PC Dependency:** v1 relies on a USB-connected PC running Python → *Planned:* Custom **ESP32 + MAX30003 PCB** for standalone edge processing and Wi-Fi audit logging.
* **Commercial Target:** Transitioning toward B2B commercial retail security (smart cash register drawers and stockroom vaults) with a multi-tenant companion dashboard (React/Tailwind + Supabase).

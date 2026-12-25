# ME3021 Analog Position Servo — Real-Hardware BOM & Breadboard Assembly Guide

This guide translates the verified Simscape Electrical design (**Kp = 6.0, Cd = 2.2 µF, Rs = 2.2 kΩ**) into exact, buyable components from Turkish suppliers (Robotistan, Direnc.net, Arkotek Elektronik, or Perpa İş Merkezi) and provides pin-by-pin breadboard wiring and lab test instructions.

---

## 1. Ordered Bill of Materials (Robotistan Order Placed — Dec 22, 2026)

*All 15 project items ordered from **Robotistan** (**787.77 TL** parts + **149.99 TL** shipping = **937.76 TL** project total). Includes spares for short-circuit/mechanical-stop protection.*

| Ordered Qty | Used | Component | Exact Ordered Specification | Role / Notes |
| :---: | :---: | :--- | :--- | :--- |
| **2** | 1 | **TL082CN** | Dual JFET-Input Op-Amp, **DIP-8** | Stage 1 Inverting Summer (Op-Amp A) + Stage 2 Buffer (Op-Amp B) *(1 active + 1 spare; replaces 2× TL081)* |
| **3** | 1 | **BD139** | NPN BJT, **TO-126**, 80 V, 1.5 A | Stage 2 Class-AB Push-Pull high-side driver *(replaces out-of-stock L272M; 1 active + 2 spares)* |
| **3** | 1 | **BD140** | PNP BJT, **TO-126**, 80 V, 1.5 A | Stage 2 Class-AB Push-Pull low-side driver *(1 active + 2 spares)* |
| **1** | 1 | **DC Gearmotor (N20)** | **12 V, 12 mm, 120 RPM**, 3 mm D-shaft (100 mA no-load, 0.8 A stall) | Plant *(60 RPM was out of stock)* |
| **4** | 3 | **100 kΩ Potentiometer** | **L-KLS4-R0902N-B100K-L25-F-K** (9 mm vertical linear, ~280° travel, 2.5 mm pin pitch) | Setpoint, Feedback, Gain pots *(3 active + 1 spare; no panel nut → mount with 3D-printed bracket)* |
| **50** | 3 | **10 kΩ Resistor** | 1/2 W, 5% Carbon Film | 2× `R1` (`R1_sp`, `R1_fb`), 1× `Rf_base` *(pick closest-matched pair w/ multimeter for `R1_sp`/`R1_fb`!)* |
| **50** | 1 | **2.2 kΩ Resistor** | 1/4 W, 5% Carbon Film | `Rs` (PD derivative filter) |
| **50** | 1–2 | **100 Ω Resistor** | 1/4 W, 5% Carbon Film | Base drive resistor (`TL082 Pin 7 → BD139/BD140 bases`; can use 2× parallel = `50 Ω` for lower drop) |
| **5** | 5 | **470 nF Capacitor** | **63 V Non-Polarized Polyester Film** | **5× in parallel = `2.35 µF`** for `Cd` *(MUST be non-polarized; wiper swings ±12 V)* |
| **25** | 3–5 | **100 nF Capacitor** | Ceramic (50 V+) | 2× on `TL082` Pins 8 & 4 to GND + **1× directly across N20 motor terminals** (brush EMI suppression) |
| **50** | 2 | **1N4004 Diode** | 400 V, 1 A Axial Rectifier | **Inductive kickback flyback protection** from Motor node to `+12 V` and `-12 V` rails |
| **2** | 2 | **220 µF Capacitor** | **35 V Radial Electrolytic** | **Bulk rail decoupling** on breadboard `+12 V → GND` and `GND → -12 V` rails *(NOT for `Cd`!)* |
| **1** | 1 | **Breadboard** | 830-pin solderless breadboard | Prototyping |
| **1** | 1 | **M-M Jumper Cables** | 40-pin, 30 cm Male-to-Male | Breadboard wiring *(cut 1 wire in half & solder to N20 motor lugs for pluggable motor leads)* |
| **1** | 1 | **M-F Jumper Cables** | 40-pin, 10 cm Male-to-Female | Potentiometer connections to breadboard |
| *(3D Print)* | 1 | **Coupler + Bracket** | **3D-printed PLA** coaxial N20 + 9 mm pot holder & 3 mm D-shaft coupler | Measure pot shaft on arrival, then print coaxial mount + coupler + pointer |

> [!CAUTION]
> **Do NOT use the polarized `220 µF 35V` electrolytic capacitors for `Cd`!** Because the feedback potentiometer wiper swings between **−12 V and +12 V**, a polarized electrolytic capacitor will be reverse-biased and fail. Use ONLY the **5× `470 nF 63V` non-polarized polyester film capacitors wired in parallel (`2.35 µF`)** for `Cd`. The `220 µF 35V` electrolytics are ONLY for the `+12 V` and `−12 V` power rails!

---

## 2. Pin-by-Pin Breadboard Wiring Table

Power rails: **+12 V**, **GND (0 V)**, **−12 V** from dual-channel lab DC power supply.

### A. Potentiometers & Input Resistors
| Part | Pin / Terminal | Connect To | Notes |
| :--- | :--- | :--- | :--- |
| **Setpoint Pot (100 kΩ)** | Pin 1 (CCW) | **−12 V** | Center knob = 0° (0 V) |
| | Pin 2 (Wiper) | One side of **R1_sp (10 kΩ)** | Other side of `R1_sp` → TL081 Pin 2 |
| | Pin 3 (CW) | **+12 V** | |
| **Feedback Pot (100 kΩ)** | Pin 1 (CCW) | **+12 V** | **Wired opposite** to Setpoint Pot! |
| | Pin 2 (Wiper) | One side of **R1_fb (10 kΩ)** | Other side of `R1_fb` → TL081 Pin 2 |
| | Pin 3 (CW) | **−12 V** | |
| **Gain Pot (100 kΩ)** | Pin 2 (Wiper) + Pin 1 | In series with **10 kΩ** fixed `Rf_base` | Connect between TL081 Pin 6 and Pin 2 |
| | *(Preset before power-on)* | Measure with multimeter | Set total `Rf = 50 kΩ` (for `Kp = 5`) or **`60 kΩ` (for `Kp = 6.0`, design)** |

### B. Stage 1 — TL081 (DIP-8, Inverting Summer)
| TL081 Pin | Function | Connect To |
| :---: | :--- | :--- |
| **1** | Offset Null | Leave unconnected (NC) |
| **2** | Inverting Input (−) | Junction of `R1_sp`, `R1_fb`, `Rf` (and `Rs` when PD is enabled) |
| **3** | Non-Inverting Input (+) | **GND (0 V)** |
| **4** | $V_{CC-}$ | **−12 V** rail + **100 nF** to GND |
| **5** | Offset Null | Leave unconnected (NC) |
| **6** | Output | L272M **Pin 1** (`+IN1`) + one end of `Rf` |
| **7** | $V_{CC+}$ | **+12 V** rail + **100 nF** to GND |
| **8** | NC | Leave unconnected |

### C. Stage 2 — L272M (DIP-8, Power Op-Amp Voltage Follower)
*Verify notch/dot on the DIP-8 package! L272M has TWO power op-amps inside; we use **Op-Amp 1** (Pins 1, 2, 3) and power rails (Pins 4, 8).*

| L272M Pin | Function | Connect To |
| :---: | :--- | :--- |
| **1** | `+IN1` (Non-Inverting) | TL081 **Pin 6** |
| **2** | `−IN1` (Inverting) | **Pin 3 (`OUT1`)** (unity-gain follower) |
| **3** | `OUT1` | **DC Motor `(−)` lead** *(if motor runs away from target, swap motor leads!)* |
| **4** | $+V_S$ | **+12 V** rail + **100 nF** to GND |
| **5, 6, 7** | Op-Amp 2 (`−IN2`, `+IN2`, `OUT2`) | Tie `+IN2` (6) to GND, `−IN2` (5) to `OUT2` (7) so Op-Amp 2 doesn't oscillate |
| **8** | $-V_S$ (or GND on single-supply) | **−12 V** rail + **100 nF** to GND |

> [!IMPORTANT]
> **Handout vs. L272M DIP-8 Pinout Note:** The schematic on page 1 of the handout shows pin numbers for a different package (`pin 7/8/1`). Always follow the actual **L272M DIP-8 datasheet** above (**Pin 4 = +12 V, Pin 8 = −12 V, Pin 1 = +IN1, Pin 2 = −IN1, Pin 3 = OUT1**), exactly as the handout instructs: *"Check every pin number against the TL081 and L272 datasheets before wiring."*

### D. Option B (Backup if L272M is Out of Stock): TL081 + BD139/BD140 Class-AB Push-Pull Driver
If **L272M** cannot be found at Arkotek or Perpa, replace Stage 2 with a **2nd TL081** (or use a single **TL082** dual op-amp for Stage 1 + Stage 2) driving a complementary **BD139 (NPN) / BD140 (PNP)** emitter-follower pair **inside the op-amp feedback loop** (which automatically eliminates the ±0.7 V crossover deadband).

**Extra Parts Needed for Option B (all widely in stock at Direnc.net / Robotistan):**
- 1× **TL081** (2nd op-amp for Stage 2 buffer; or replace both TL081s with 1× **TL082**)
- 1× **BD139** (NPN, TO-126, 80 V, 1.5 A)
- 1× **BD140** (PNP, TO-126, 80 V, 1.5 A)
- 2× **1N4148** (optional Class-AB bias diodes — op-amp feedback already cancels crossover distortion, so bases can be tied directly to Stage 2 TL081 Pin 6 via a 100 Ω base resistor for simplicity and zero thermal runaway risk!)
- 1× **100 Ω** (1/4 W resistor, Stage 2 TL081 Pin 6 → joined bases of BD139 & BD140)

**BD139 / BD140 (TO-126) Pinout — Looking at printed flat face, pins pointing down:**
- **Pin 1:** Emitter (`E`) | **Pin 2:** Collector (`C`) | **Pin 3:** Base (`B`)

| Part | Pin | Connect To |
| :--- | :---: | :--- |
| **Stage 2 TL081** | Pin 3 (`+IN`) | Stage 1 TL081 **Pin 6** |
| | Pin 2 (`−IN`) | **Joined Emitters** of BD139 & BD140 (closes feedback loop around transistors!) |
| | Pin 6 (`OUT`) | One end of `100 Ω` resistor (other end → Pin 3 Base of both BD139 & BD140) |
| | Pin 7 / Pin 4 | `+12 V` / `−12 V` (each with 100 nF to GND) |
| **BD139 (NPN)** | Pin 2 (`C`) | **+12 V** rail |
| | Pin 3 (`B`) | Joined with BD140 Base (via `100 Ω` from Stage 2 TL081 Pin 6) |
| | Pin 1 (`E`) | Joined with BD140 Emitter → **DC Motor `(−)` lead** & Stage 2 TL081 **Pin 2** |
| **BD140 (PNP)** | Pin 2 (`C`) | **−12 V** rail |
| | Pin 3 (`B`) | Joined with BD139 Base |
| | Pin 1 (`E`) | Joined with BD139 Emitter → **DC Motor `(−)` lead** & Stage 2 TL081 **Pin 2** |

**Single-IC Variant Using 1× TL082CN (DIP-8 Dual Op-Amp — Robotistan Order):**
If you use a single **TL082CN** for both Stage 1 (Op-Amp A) and Stage 2 (Op-Amp B), wire it as follows (with `BD139`/`BD140` identical to above):

| TL082CN Pin | Function | Connect To |
| :---: | :--- | :--- |
| **1** | `OUT A` (Stage 1 Output) | **Pin 5 (`+IN B`)** + one end of `Rf` (`10 kΩ` + gain pot) |
| **2** | `−IN A` (Stage 1 Inverting) | Junction of `R1_sp`, `R1_fb`, `Rf` (and `Rs` when PD is enabled) |
| **3** | `+IN A` (Stage 1 Non-Inverting) | **GND (0 V)** |
| **4** | $V_{CC-}$ | **−12 V** rail + **100 nF** to GND |
| **5** | `+IN B` (Stage 2 Non-Inverting) | **Pin 1 (`OUT A`)** |
| **6** | `−IN B` (Stage 2 Inverting) | **Joined Emitters** of BD139 & BD140 (closes feedback loop!) |
| **7** | `OUT B` (Stage 2 Output) | One end of `100 Ω` resistor (other end → Joined Bases of BD139 & BD140) |
| **8** | $V_{CC+}$ | **+12 V** rail + **100 nF** to GND |

*Note: Output swing with BD139/BD140 is ≈ ±9.5 V (10 V TL08x swing minus ~0.5–0.7 V $V_{BE}$), giving nearly identical servo performance to L272M (verified in `04_Simulasyon_MATLAB/analog_servo_pushpull_backup.slx` with both `2.20 µF` and `5× 470 nF = 2.35 µF`: `OS = 0.07%`, `t_s = 0.548 s`, `e_ss = −0.13°`).*

### E. Protection, Decoupling & PD Add-On Branch (Ordered Robotistan Build)
1. **Power-Rail Bulk Electrolytic Decoupling (`2× 220 µF 35V`) — CHECK POLARITY!**
   - **`+12 V` rail:** Long leg (`+`) → **`+12 V`**, Stripe/short leg (`−`) → **`GND (0 V)`**.
   - **`−12 V` rail:** Long leg (`+`) → **`GND (0 V)`**, Stripe/short leg (`−`) → **`−12 V`** *(GND is more positive than −12 V!)*.
2. **Motor Flyback Protection (`2× 1N4004`) & Brush EMI Cap (`1× 100 nF`):**
   - **Diode D1 (`1N4004`):** Anode → **Joined Emitters / Motor `(−)` node**, Cathode (silver band) → **`+12 V` rail**.
   - **Diode D2 (`1N4004`):** Anode → **`−12 V` rail**, Cathode (silver band) → **Joined Emitters / Motor `(−)` node**.
   - **Motor EMI Cap (`100 nF` ceramic):** Solder or connect directly across the two **N20 motor terminals** (`(+)` and `(−)`).
3. **PD Add-On Branch (Feedback `R1` Only):**
   - Wire all **5× `470 nF 63V` non-polarized polyester capacitors in parallel** (`C_d = 2.35 µF`) across two breadboard rows, then connect in series with **`Rs = 2.2 kΩ`**.
   - Place this series pair **across `R1_fb` only** (from **Feedback Pot Wiper** to **TL082 Pin 2**).
   - For **Test 2 (P-only)**, simply unplug one leg of `Rs`; for **Test 3 (PD)**, plug it back in.

---

## 3. Safety & Commissioning Checklist
1. **Wire with power supply OFF.** Double-check `+12 V`, `−12 V`, and `GND` rails with a multimeter before inserting ICs.
2. **Start with the gain pot at minimum** (`Rf = 10 kΩ`, `Kp = 1`).
3. **Motor Polarity Check (Crucial):** Set setpoint to `+30°` and briefly power on.
   - If the shaft moves **toward** the feedback pot's matching angle and stops → polarity is correct!
   - If the shaft runs **away** toward the end-stop → **power off immediately** and swap the two DC motor leads.
4. **Stay within ±120°:** WH148 pots have a 300° mechanical stop; driving past ±150° can break the pot.
5. **Do not stall the motor for long:** L272M supplies up to 1 A and heats up under stall.

---

## 4. Lab Oscilloscope Test Procedure (Tests 1–3)
- **Channel 1 (Yellow):** Setpoint wiper voltage $V_{\text{ref}}$ ($0.08\,\text{V/deg}$).
- **Channel 2 (Blue):** Feedback wiper voltage $V_{\text{fb}}$ ($-0.08\,\text{V/deg}$; invert on scope for direct comparison).
- **Test 1 (Open Loop):** Disconnect TL081 Pin 6 from L272M Pin 1; apply a **+5 V step** to L272M Pin 1. Measure $\Delta V_{\text{fb}} / \Delta t$ slope to get shaft speed ($\text{RPM} = \frac{|\Delta V_{\text{fb}}/\Delta t|}{0.08 \times 6}$) and time constant $\tau$ (63.2% of steady-state speed).
- **Test 2 (P Control):** Remove `Cd`–`Rs` branch. Set `Rf = 10 kΩ` (`Kp = 1`), `30 kΩ` (`Kp = 3`), and `60 kΩ` (`Kp = 6`). Step setpoint pot by `90°` (`ΔV_ref = 7.2 V`, e.g. `0 V → +7.2 V` or `-3.6 V → +3.6 V`) and capture on scope.
- **Test 3 (PD Control):** Keep `Kp = 6` (`Rf = 60 kΩ`), insert `Cd = 2.2 µF` + `Rs = 2.2 kΩ` across `R1_fb`. Repeat the `90°` step and save CSV/screenshot for the report comparison table.

---

## 5. Live Demo Cheat Sheet (Handout Questions)
1. **What happens if the gain pot is turned up (`Kp` increases)?**
   - Faster rise time and smaller steady-state error ($e_{ss} \propto \tau_{\text{friction}}/K_p$), **but** phase margin drops → larger overshoot and ringing (eventually sustained oscillation if `Kp` is too high).
2. **What happens if `Cd` is removed (PD → P)?**
   - Derivative damping ($K_d = R_f C_d$) disappears → overshoot increases and settling time gets longer (especially at high `Kp`).
3. **Why is `Cd` placed only on the feedback pot's `R1` instead of both inputs?**
   - That implements **derivative-on-measurement** rather than derivative-on-error, which avoids a massive "derivative kick" saturating the TL081/L272M when a step setpoint is applied.
4. **Why is `Rs` in series with `Cd`?**
   - `Rs` limits high-frequency gain to $R_f / R_s$ with filter pole $\tau_f = R_s C_d = 4.84\,\text{ms}$, preventing op-amp oscillation and high-frequency noise amplification from the pot wiper.

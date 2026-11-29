# BMW i3 (I01) – BeamNG Mod Research Dossier

*Compiled 31 Oct 2026 · Default target: 2019 i3 120Ah and i3s 120Ah (REx noted) · Confidence: **High** = official BMW, **Medium** = reputable third party, **Low** = estimate/derived/memory*

**Coverage note (read first):** Sections 1–4, the AVAS part of 7, and 9 are backed by BMW press/tech documents and spec databases found in this pass. Sections 5, 6 and 8 are only lightly sourced – I did not find official dashboard fonts, paint-code lists, spring rates, camber/caster/toe, or a published torque curve, and I have **not** guessed them. Those are listed in section 10. Source keys \[S#\] are at the bottom.

**Update, second pass (1 Nov 2026):** I fetched BMW's official Media Information 11/2018 for the 120Ah cars (S26) and BMW's 2020 i3/i3s brochure (S27). They now override earlier numbers wherever they differ, notably: i3s length 4006 mm, height 1590 mm, track 1592/1578 mm, turning circle 10.31 m; unladen axle split 48/52 (i3) and 47/53 (i3s); i3s peak power at 7000 rpm (not 4800); base-car tires 155/70R19 on both axles; six paint colors with codes; four interior designs. Spring rates, anti-roll bars and alignment are still **unverified** – BMW does not publish them.

**Update, third pass (29 Nov 2026):** OEM parts data (S29–S31) confirmed the rear brake rotor is **280 × 10 mm solid** (BMW `#34216861013`) and confirmed single-piston caliper diameters (**54 mm front** `#34116860269`, **34 mm rear EPB** `#34216860005`). Added 2013 Euro NCAP crash results (**4 stars**, 86% adult / 81% child; corrected from a 5-star misreport in Pass 3) and noted aftermarket ARB listings (**27/16 mm** base vs Report A's 25/19 mm). Alignment, spring/damper rates, CG height, wheel weights, and instrumented skidpad/braking/regen curves remain publicly unverified.

## One-page summary (2019 i3 120Ah / i3s 120Ah)

| Parameter | i3 120Ah | i3s 120Ah | Unit | Source/Confidence |
| --- | --- | --- | --- | --- |
| Length / width / height (roof fin) | 4011 / 1775 / 1598 | 4006 / 1791 / 1590 | mm | S26 – High |
| Wheelbase | 2570 | 2570 | mm | S26 – High |
| Track front / rear | 1571 / 1576 | 1592 / 1578 | mm | S26 – High |
| Overhang front / rear | 715 / 726 | 714 / 722 | mm | S26 – High |
| Ground clearance | 139 | 131 | mm | S26 – High |
| Unladen weight EU (incl. 75 kg driver) / DIN | 1345 / 1270 | 1365 / 1290 | kg | S26 – High |
| Unladen axle load front / rear | 48 / 52 | 47 / 53 | % | S26 – High |
| Cd × frontal area | 0.29 × 2.38 | 0.30 × 2.41 | – / m² | S26 – High |
| Peak power / torque | 125 kW / 250 Nm | 135 kW / 270 Nm | – | S26, S27 – High |
| Peak-power speed | 4775 (diagram) / 4800 (table) | 7000 | rpm | S26, S27 – High |
| Torque plateau | 0–4775 | 0–4500 | rpm | S26 diagram – High |
| Rated output | 75 kW at 4800 | 75 kW at 4800 | – | S26 – High |
| Fixed gear ratio | 9.665:1 | 9.665:1 | – | S26 – High |
| 0–100 km/h | 7.3 | 6.9 | s | S26 – High |
| 0–60 km/h | 3.8 | 3.7 | s | S26 – High |
| 80–120 km/h | 5.1 | 4.3 | s | S26 – High |
| 0–60 mph | 7.2 | 6.8 | s | S1, S28 – High/Medium |
| Top speed (electronically limited) | 150 | 160 | km/h | S26 – High |
| Battery gross / net / voltage | 42.2 / 37.9 / 352 | same | kWh / V | S26 – High |
| Max recuperation | up to 50 | up to 50 | kW | S26 – High |
| Range, NEDC-equivalent / WLTP / BMW 'practical' | 359 / 285–310 / up to 260 | 330–345 / 270–285 / up to 260 | km | S26 – High (provisional) |
| EU consumption (NEDC-equiv.) | 13.1 | 14.0–14.6 | kWh/100 km | S26 – High |
| Charging, 0–80% | DC 50 kW ≈45 min; AC 11 kW ≈3.1 h | same | – | S26 – High |
| Steering | EPS, 14:1 | EPS, 14:1 (own sport torque map) | – | S26, S27 – High |
| Standard tires / rims | 155/70R19 on 5J×19, both axles | 175/55R20 on 5.5J×20 front, 195/50R20 on 6J×20 rear | – | S26 – High |

## 0. Variant list and what to model

| Variant | Years | Battery (gross/net) | Output | Notes | Model it? |
| --- | --- | --- | --- | --- | --- |
| i3 60Ah (+REx) | 2013–2016 | \~22 / 18.8 kWh | 125 kW / 250 Nm | DIN 1195 kg (BEV); original small cell | Optional, earlier-year config |
| i3 94Ah (+REx) | 2016–2018 | 33.2 / 27.2 kWh (one source says 33.77) | 125 kW / 250 Nm | DIN \~1245 kg BEV; 1365 kg REx | Optional |
| i3s 94Ah (+REx) | late 2017–2018 | 33.2 kWh | 135 kW / 270 Nm | Wider track/fenders, sport suspension | Optional |
| **i3 120Ah** | 2019–2022 | **42.2 / 37.9 kWh** | **125 kW / 250 Nm** | Final BEV generation | **Yes – base** |
| **i3s 120Ah** | 2019–2022 | **42.2 / 37.9 kWh** | **135 kW / 270 Nm** | 20-inch staggered wheels standard-ish, wider body | **Yes – sport config** |
| i3 / i3s 120Ah REx | 2019–2022 | same | same + 28 kW generator | Heavier (+\~140 kg US); Cd \~0.30 | **Yes – as a config** |
| Regional versions | – | – | – | Not exhaustively catalogued here (e.g. Japan, China, UK variants). Only a Japan facelift sheet was found \[S7\]. | Decide after base car is done |

Production ended July 2022 (S10-adjacent news item, ArenaEV, Medium). **Recommendation:** build one 2019+ body (facelift front end), with three configs: i3 120Ah, i3s 120Ah (wider body/track, 20-inch wheels) and a REx option. Earlier battery sizes only change mass, capacity and range.

## 1. Dimensions and body

| Parameter | Value (i3 / i3s) | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Length | 4011 / 4006 | mm | S26 – High |
| Width excl. mirrors | 1775 / 1791 | mm | S26 – High |
| Width incl. mirrors | 2039 (i3); i3s not found | mm | S9, S8 – Medium |
| Height (with roof fin) | 1598 / 1590 | mm | S26 – High |
| Wheelbase | 2570 / 2570 | mm | S26 – High |
| Track front / rear | 1571 / 1576 and 1592 / 1578. BMW's brochure drawing (S27) shows 1577 and 1570 for the rear track, so the rear value may differ by a few mm between documents | mm | S26 – High; rear Medium |
| Overhang front / rear | 715 / 726 and 714 / 722 | mm | S26 – High |
| Ground clearance | 139 / 131 | mm | S26 – High |
| Unladen weight EU / DIN | 1345 / 1270 and 1365 / 1290 (EU includes 75 kg driver) | kg | S26 – High |
| Max permissible weight / payload | 1710 / 440 and 1730 / 440 | kg | S26 – High |
| Max axle load front / rear | 770 / 965 and 770 / 980 | kg | S26 – High |
| Unladen axle load front / rear | 48 / 52 and 47 / 53 (BMW marketing calls it 'ideal 50:50') | % | S26, S27 – High |
| Drag coefficient / frontal area | 0.29 / 2.38 and 0.30 / 2.41 | – / m² | S26 – High |
| Turning circle | 9.86 / 10.31 | m | S26 – High |
| Luggage volume | 260–1100 | L | S26 – High |
| Doors / seats | 5 / 4 | – | S26 – High |

**Construction (BMW LifeDrive):** passenger cell ('Life module') is carbon-fibre-reinforced plastic (CFRP); the 'Drive module' is essentially all aluminium and carries battery, motor, suspension, and the crash structure; outer skin is injection-molded thermoplastic panels; modules are bolted and bonded; instrument-panel carrier is magnesium (S6, S20 – High/Medium). The CFRP cell's stiffness is why no B-pillar is needed; the doors are opposing 'coach' doors with the rear doors hinged at the back (S6, S20).

**Crash-behavior implications for modeling (Euro NCAP 2013 + engineering inference):** In 2013 Euro NCAP testing, the i3 earned **4 out of 5 stars** (86% adult, 81% child, 57% pedestrian, 55% safety assist — docked primarily for pedestrian bonnet-edge/A-pillar stiffness, rear seatbelt reminder, and weak chest protection in the severe side-pole test, while scoring maximum points in the side-barrier impact and strong frontal-offset stability). The aluminium Drive module is where energy is absorbed (BMW describes defined crash zones there), so front/rear rails and the motor/battery frame should crumple progressively. The CFRP cell should be very stiff and, when overloaded, fail by cracking/delaminating rather than bending. Thermoplastic skin panels should flex and spring back under light loads and pop off/crack under heavy ones. The battery floor should be the stiffest, lowest mass in the model.

## 2. Powertrain (electric)

| Parameter | Value (i3 / i3s) | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Motor type | Hybrid synchronous with integrated power electronics, charger and generator (regen) function; rear-mounted. Motor code IB1P25B (parts database, Report A) vs IB1P23M0 (older listing) – unresolved | – | S26 – High; code Medium |
| Peak power | 125 / 135 | kW | S26 – High |
| Peak torque (from 0 rpm) | 250 / 270 | Nm | S26 – High |
| Speed of peak power | 4775 (diagram) or 4800 (table) / 7000 | rpm | S26, S27 – High |
| Torque plateau | 250 Nm to 4775 rpm / 270 Nm to 4500 rpm | rpm | S26 diagram – High |
| Rated output | 75 (102 hp) at 4800, both cars | kW | S26 – High; BMW does not define 'rated' |
| Max motor rpm | \~11,400 – appears in both outside reports, no official source; BMW's chart axis runs to 12,000 rpm | rpm | Low–Medium |
| Single-speed ratio | 9.665:1 | – | S26 – High |
| Top speed (limited) | 150 / 160 | km/h | S26 – High |
| Eco Pro+ | Accelerator detent around 56 mph that can be pushed through; Eco Pro detent is adjustable 50–80 mph | mph | S28 – Medium |
| 0–100 km/h | 7.3 / 6.9 | s | S26 – High |
| 0–60 km/h | 3.8 / 3.7 | s | S26 – High |
| 80–120 km/h | 5.1 / 4.3 | s | S26 – High |
| 0–60 mph | 7.2 / 6.8 (REx i3s 7.6 in one test) | s | S1, S28 – High/Medium |
| Power-to-weight (DIN) | 10.2 / 9.6 | kg/kW | S26 – High |
| Max recuperation | up to 50 | kW | S26 – High |

**Cross-check for max rpm:** 150 km/h = 41.7 m/s; with a \~0.35 m rolling radius (175/60R19) wheel speed is \~1140 rpm; × 9.665 ≈ 11,000 rpm at the limiter. That is consistent with a \~11–11.5k rpm motor limit.

**Torque / power curve:** BMW's 11/2018 sheet (S26) contains a torque/power chart for each car, but the text extraction only returned the labels. The anchors are official; points marked Low are my interpolation. For exact shapes, open the PDF (BMW newsroom, Technical specifications 11/2018) and trace the chart.

| Motor rpm | i3 torque (Nm) | i3s torque (Nm) | Confidence |
| --- | --- | --- | --- |
| 0 | 250 | 270 | High (BMW chart) |
| 4500 | 250 | 270 (end of plateau, ≈127 kW) | High |
| 4775 | 250 (125 kW peak) | \~257 | High / Low |
| 5000 | \~239 | \~246 | Low |
| 6000 | \~199 | \~210 | Low |
| 7000 | \~170 | 184 (135 kW peak) | Low / High |
| 8000 | \~149 | \~161 | Low |
| 10000 | \~119 | not estimated | Low |
| 11400 | \~105 | not estimated | Low |

(i3: constant 125 kW above 4775 rpm. i3s: power rises linearly from 127 kW at 4500 rpm to the official 135 kW at 7000 rpm, then I assume constant power. BMW explicitly places the i3s peak at 7000 rpm, so the two cars do not share a 4800 rpm corner point. Real tapers above the peak are unknown.)

**Regen / one-pedal behavior:** BMW lists up to 50 kW recuperation (S1). Strength settings, blend with friction brakes and the speed at which coast-regen fades are **not documented in what I found**. Community-known behavior (Low): lift-off decelerates strongly, and the brake lights come on once decel exceeds a threshold. Treat it as a tunable parameter and calibrate by measuring decel from a real car (checklist).

**REx variant:**

| Parameter | Value | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Engine | 647 cc in-line 2-cylinder, 4 valves/cyl, BMW Motorrad scooter-derived | – | S3, S19 – High/Medium |
| Bore × stroke | 79 × 66 | mm | S3 – High |
| Power | 28 kW (38 PS) at 5000 rpm | – | S3 – High |
| Torque | 56 Nm at 4500 rpm | – | S7 – High |
| Compression | 10.6:1 | – | S9-type DB – Medium |
| Fuel tank | 9 L (≈2.4 US gal; tank in front section) | L | S3, S19 – High/Medium |
| Role | Drives a generator only; no mechanical link to wheels; engine sits next to the motor over the rear axle | – | S19 – Medium |
| Trigger point | Low state-of-charge; exact SOC threshold differs between US and EU and with 'hold SOC' options – **not verified here** | – | **Low** |

## 3. Battery and electrical

| Parameter | Value | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Gross / net energy (120Ah) | 42.2 / 37.9 | kWh | S26 – High |
| Nominal voltage / capacity | 352 / 120 | V / Ah | S26 – High |
| Cells | 96 prismatic, 96s1p, 8 modules × 12 cells | – | S1, S11 – High |
| Cell | Samsung SDI 120 Ah, NCM622 | – | S10, S11 – Medium |
| Pack mass | 278 (120Ah); 256 (94Ah) | kg | S11 – Medium |
| Pack location | Under the floor between axles, inside the aluminium Drive module | – | S27, S11 – High |
| Max DC charge | 50 (≈49 kW observed peak) | kW | S26, S14 – High/Medium |
| AC charge | 11 kW (EU, 3-phase); 7.4 kW (US) | kW | S26, S1 – High |
| Charge times, 0–80% | DC ≈45 min; 11 kW ≈3.1 h; 3.7 kW ≈9.4 h; 2.4 kW household ≈15 h | – | S26 – High |
| Max discharge power | ≈ motor peak 125–135 kW plus auxiliaries; no battery-specific limit found | kW | Low |
| EPA range | 153 | mi | S1 – High |
| Range, NEDC-equivalent | 359 (i3) / 330–345 (i3s) | km | S26 – High |
| Range, WLTP | 285–310 (i3) / 270–285 (i3s) | km | S26 – High (provisional) |
| BMW practical range (20 °C, Comfort) | up to 260 | km | S26 – High |
| EU consumption (NEDC-equiv.) | 13.1 (i3) / 14.0–14.6 (i3s) | kWh/100 km | S26 – High |
| Derived consumption | 37.9 kWh over 260 km ≈ 146 Wh/km; over a realistic \~225 km ≈ 168 Wh/km (≈270 Wh/mi) | Wh/km | Low (derived) |
| Thermal management | Active battery cooling standard; battery heating only with the seat-heating option; capacity and range best near \~20 °C; heat pump optional | – | S27 – High |
| 12 V system | Not found | – | Gap |

## 4. Chassis, suspension, steering, brakes

| Parameter | Value | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Front suspension | Aluminium single-joint MacPherson strut with anti-dive geometry, coil springs, anti-roll bar | – | S26 – High |
| Rear suspension | Aluminium five-link axle mounted directly to the Drive module, coil springs, anti-roll bar | – | S26 – High |
| i3s sport suspension | 10 mm lower, tighter springs and dampers, stiffer front stabiliser, own steering torque map; wide arch trims | mm | S27, S28 – High (qualitative only) |
| Spring rates (starting estimate) | Front \~21, rear \~39 N/mm at the spring, from official 48/52 unladen axle load (1345 kg), unsprung 32/40 kg per corner, 1.3/1.5 Hz ride frequency, motion ratios 0.96/0.84. i3s: add roughly 10–15%. Report A: 20/41.5 (45/55 split); Report B: 30/25 | N/mm | **Low** – no published figure; motion ratios and unsprung masses unverified |
| Damper curves | Not found. Generic start: rebound about 3× compression at high piston speed | – | Low |
| Anti-roll bar diameter | **Conflict:** aftermarket catalogues list **27 mm front / ~16 mm rear** (i3) and **28 mm front / ~18 mm rear** (i3s, S33); Report A lists 25 / 19 mm (i3) and 28 / 20 mm (i3s). Front-biased 27/16 mm is more typical for RWD understeer balance, but OEM part diameters still need direct ETK check | mm | Low–Medium |
| Alignment (factory) | Report A: front camber −0.50° ±0.50, caster +5.5°, toe +0.18° (tie-rod adjustable); rear camber −1.67° ±0.15, toe +0.28°, rear adjustable by eccentrics. Report B (estimates): caster \~+7°, toe \~0°, rear non-adjustable. **Conflict** | deg | Low–Medium – confirm with BMW workshop data |
| Steering | Electric power steering, ratio 14:1 for both cars; Sport mode makes it heavier, Eco/Comfort lighter | – | S26, S27, S28 – High |
| Turns lock-to-lock | \~2.5 (Report A) vs \~2.7 (Report B estimate). Geometry check: 9.86 m circle on a 2.57 m wheelbase needs \~32° outer-wheel lock; 14:1 gives 2.5 turns for ±32° | turns | Low–Medium |
| Turning circle | 9.86 (i3) / 10.31 (i3s) curb-to-curb | m | S26 – High |
| Brakes (BMW) | **Resolved:** BMW part `#34216861013` (S31) and Brembo catalogue (S21) confirm the rear disc is **280 × 10 mm solid** (single-piece), overriding the 'vented front/rear' wording on BMW's summary sheet | – | S21, S31 – Medium/High |
| Front brake | 280 × 20 mm internally vented (min. 18.4 mm) | mm | S21 – Medium/High |
| Rear brake | 280 × 10 mm solid (min. 8.4 mm; BMW `#34216861013`) | mm | S21, S31 – Medium/High |
| Brake pads | Front 131 × 53–65 × 14 mm; rear 123 × 46–48 × 16 mm | mm | S21 – Medium/High |
| Caliper piston diameter | Single-piston floating calipers: **54.0 mm front** (BMW `#34116860269`, S29) / **34.0 mm rear EPB** (BMW `#34216860005`, S30) | mm | S29, S30 – Medium |
| ABS / DSC thresholds | Not found | – | Gap |
| Standard wheels / tires, i3 | 5J×19 ET43 with 155/70R19 84Q on both axles (BMW 11/2018). Optional mixed 19-inch wheels: 5J ET43 front, 5.5J×19 ET53 rear with 175/60R19 86Q | in / mm | S26, S22, S23 – High |
| 20-inch, i3 (option) | Front 5J×20 ET43 with 155/60R20 80Q; rear 5.5J×20 ET53 with 175/55R20 (rear offset from Report A, fits the pattern) | in / mm | S22 – High/Medium |
| 20-inch, i3s (Style 431) | Front 5.5J×20 ET33 with 175/55R20 89T; rear 6J×20 ET39 with 195/50R20 93T | in / mm | S26, S22 – High |
| Bolt pattern / centre bore / fasteners | 5×112 mm / 66.6 mm / M14×1.25 lug bolts, 140 Nm | – | S22, S23 – High |
| Cold pressures (normal load) | 2.3 front / 2.8 rear (33 / 41 psi). Fully laden 2.8 / 3.2 bar (Report A only) | bar | S22 – High / Low |
| Factory tire model | Bridgestone Ecopia EP500 (both reports agree; S27/S28 confirm narrow low-rolling-resistance sizes but not the model) | – | Medium |
| Nominal tire diameter | 699.6 (155/70R19), 692.6 (175/60R19), 694.0 (155/60R20), 700.5 (175/55R20), 703.0 (195/50R20); unloaded | mm | Derived from size – High |
| Wheel weight | Conflict: A says 19-inch 8.0 / 8.7 kg, 20-inch 7.7 / 8.6 / 9.1 kg; B says 19-inch 8.24 kg, 20-inch 10.92 kg. KOED listings (Report B's source) were blocked for me | kg | Low – weigh a wheel |
| Tire grip / cornering stiffness | Not found. Report A's \~750 N/deg is an unsourced estimate. Test drive: narrow tires understeer early on a track | N/deg | Low |

### Cross-check against the two extra reports

Both reports label most rows 'Found / High' but give no checkable sources, so I only upgraded what my own searches confirmed.

- **Confirmed and adopted:** wheel widths and offsets, bolt pattern, 66.6 mm bore, M14×1.25 bolts, tire pressures, brake disc sizes/thickness, pad sizes.
- **Report B errors:** 19-inch offset +28 mm (real: ET43/ET53), centre bore 72.6 mm (real: 66.6), i3s peak power 137 kW (BMW: 135), top speed called an estimate (BMW: 150 km/h limited), weight distribution 50/50 (BMW: 48/52).
- **Report A errors against BMW's sheet:** steering ratio 15.0:1 / 14.2:1 (BMW: 14:1 for both), 0–60 mph 6.8 / 6.3 s (BMW: 7.2 / 6.8), weight distribution 45/55 and 44.5/55.5 (BMW: 48/52 and 47/53), i3s track widening +10/+15 mm (BMW: +21/+2 mm), ground clearance and ride height figures. Its motion ratios and spring rates therefore rest on shaky inputs.
- **Report A is right on:** the i3 motor-speed limit idea (\~11,400 rpm is plausible), the 1.3 m/s² brake-light threshold rule, and the Atelier/Loft/Lodge/Suite names and fabric names (matched in S27).
- **Motor code:** IB1P25B (parts database, Report A) vs IB1P23M0 (older listing) – unresolved.
- **Regen:** both give 50 kW, matching BMW. Report A's 1.6–2.1 m/s² lift-off decel is unverified. Creep conflicts (A: none; B: slight in D) – test on a real car.
- **Interior/exterior details** in Report A that I could check against S27 are right (paint codes, trim names). Its 5.7-inch cluster and Protonic Blue (C01) are not in the 2020 brochure.

## 5. Interior and instruments

BMW's 2020 brochure (S27) lists four interior designs, all with a leather steering wheel and a column-mounted drive selector:

- **Atelier (base):** dark trim with grey 'Neutronic' cloth (Aragats Grey) and BMW i Blue stitching and bolster accents; kenaf-fibre trim in dash and doors, Andesite Silver matt trim finisher, black instrument panel.
- **Loft:** 'Electronic' cloth/Sensatec combination in Carum Spice Grey with brown accent, light grey dash and side panel sections, Electronic Brown trim finishers.
- **Lodge:** climate-regulating wool cloth with 'Solaric' Brown leather, instrument panel in Carum Spice Grey soft nappa leather, dark oak matt trim (eucalyptus matt optional), Satin Silver steering wheel accent.
- **Suite:** Vernasca leather in Dark Truffle on seats and instrument panel, dark oak matt wood trim, Satin Silver steering wheel accent.

Materials per BMW: kenaf fibre, almost 100% recycled polyester cloth, FSC-certified eucalyptus and oak. Other listed equipment: electric glass roof with integrated wind deflector, optional BMW i Blue seat belts, Harman Kardon system (360 W, twelve speakers), Navigation Professional with iDrive Touch Controller, foldable front armrest. **Not found:** cluster size and resolution (5.5-inch in one spec listing, 5.7-inch/800×480 in Report A, unverified), fonts and colors of the cluster, warning-light layout, and the layout of the power meter. Get those from photos of a real dash (section 8).

## 6. Exterior details

**Paint (BMW 2020 brochure, S27 – High):** six colors, two non-metallic and four metallic. Capparis White B85 and Fluid Black C2W and Mineral Grey C2V come with BMW i Blue highlights; Melbourne Red C32, Imperial Blue C1W and Blue Ridge Mountain C4Z come with Frozen Grey metallic highlights. The highlights sit on the side skirts and the double-kidney grille. A black belt runs from the bonnet across the roof to the rear, giving the two-tone look. Earlier years offered other colors (Report A lists Protonic Blue C01) – check the brochure for your model year.

**Wheels (S27):** 19-inch Star-spoke 427 (EfficientDynamics), turbine 428 and 429 with mixed tires; 20-inch double-spoke 430 and 431 (431 also in Jet Black, and on the i3s); some designs are closed for aerodynamics, four are i3-only. **Sport package:** 20-inch wheels, 10 mm lowering, wide wheel-arch trims, gloss black aero-flap sills.

**Lights etc.:** LED headlights standard, adaptive LED optional (S27); U-shaped DRL signature and tail lights described in S6/tflcar (Medium); charge port on the right rear (S8, Medium). Mirror, wiper, badge and grille details and the charge-port animation were not sourced; take them from photos. **Underbody:** flat aluminium Drive module with the battery in the middle and the motor and transmission at the rear (S27 – High).

## 7. Sound

| Item | Finding | Source/Confidence |
| --- | --- | --- |
| AVAS | BMW's 'Audible Pedestrian Protection' rises in pitch with speed and operates up to ~30–32 km/h (~20 mph); originally optional with a defeat button | S17, S34 – Medium |
| Description | A BMW spokesperson likened the standard i3 sound to a sci-fi starship turbine | S17 – Medium |
| Regulations | EU: sound from start to \~20 km/h and in reverse; US FMVSS 141: below \~30 km/h (18.6 mph), all new EVs from Sept 2020 | S17, Siemens white paper – Medium |
| Motor whine pitch vs speed | **No measured data found** – use recordings (below) | Gap |
| Door/indicator/chime/charge sounds | **Not sourced** – record or sample from real-car videos | Gap |

Sound-design tip: derive motor pitch from rpm (rpm ≈ speed × \~9.665 ÷ tire circumference), layer a high-frequency whine plus an AVAS loop that fades out near 30 km/h. I did not verify any specific YouTube recordings; search for 'BMW i3 120Ah onboard acceleration', 'BMW i3 interior sound' and 'BMW i3 AVAS' and check the license before sampling.

## 8. Reference material for modeling

- **BMW PressClub** (press.bmwgroup.com): model-year product guides, media-information sheets and press photos – source of S1–S5, S6. Highest reliability.
- **BMW Technical Information System** (bmwtechinfo.bmwgroup.com): service bulletins with tech data (S4). Full workshop manuals require paid access.
- **Owner's manual:** download the PDF for your model year from BMW's owner portal (not fetched here).
- **Blueprints / teardowns:** I did not verify specific blueprint sites or videos. Search terms: 'BMW i3 battery pack teardown' (cited by S11), 'BMW i3 carbon fiber production', 'BMW i3 underbody'. Verify image licensing before texturing from photos.

## 9. BeamNG-specific guidance

**Official docs:** BeamNG documentation (documentation.beamng.com / docs.beamng.com) documents the electric-motor shift logic controller: it handles shifting and regen for electric drivetrains, lists `motorNames`, regen factors, and notes electric motors support PRND only (S15). The docs themselves say they are incomplete, so confirm property names in-game.

**Schematic snippets (verify names against current vanilla EV jbeam files – I am not certain of every key):**

```
"vehicleController": {
  "shiftLogicName": "electricMotor",
  "motorNames": ["rearMotor"],
  "defaultRegen": 0.5,
  "brakeRegenCoef": 1
}
```

```
"rearMotor": {
  "torque": [["rpm","torque"],[0,250],[4800,250],[6000,199],[8000,149],[10000,119],[11400,105]],
  "maxRPM": 11400
}
```

The `defaultRegen`/`brakeRegenCoef` keys come from the doc example (S15). The torque array is the derived curve above; BeamNG torque values are theoretical torque before friction (subtract friction and dynamic friction to get net torque – S16 forum explanation, Medium). Battery capacity, regen power limit and energy-storage linking should be copied from a vanilla electric vehicle's jbeam and then edited, since I could not confirm exact key names.

**Community notes (S16, Medium):** the vanilla regen torque curve was reported to keep rising with speed with no plateau, which gives unrealistic high-speed regen; a community 'Updated Shiftlogic Automatic Transmissions' mod adds a constant-torque-then-constant-power regen curve, brake blending and lateral-acceleration regen fading. Useful reference for the i3's 50 kW regen limit. Check its permission terms before reuse.

**CFRP body in jbeam (Low – modeling advice, not sourced):** use a high-stiffness cabin beam set with a high deform threshold relative to its break strength so it snaps/cracks instead of bending; keep the aluminium Drive module as the progressively-deforming zone; model thermoplastic panels as flexbodies with moderate stiffness and breakable mounting beams so they pop off; use breakGroups for door skins and glass.

**Base vehicles/tools:** I did not verify which vanilla BeamNG vehicle is best as a base. Open the vanilla vehicle zips and search for `electricMotor` to find EV configs. Workflow: Blender → DAE/Collada via the BeamNG exporter, PBR materials, separate collision/LOD meshes; check the official modding docs for current texture size and LOD conventions.

## 10. Gaps and uncertainties

- **Still not verified:** spring and damper rates, motion ratios, exact OEM anti-roll bar diameters (27/16 vs 25/19 mm), alignment angles, ABS/DSC thresholds, wheel weights, tire grip, the exact shape of the torque/power curves above their peaks (BMW publishes charts; I could only read the labels), max motor rpm, regen map and creep behavior, centre-of-gravity height, roll centers, chassis stiffness, 12 V system, cluster size/fonts/colors, pre-LCI vs LCI lamp element mapping, and all sound/gear-mesh data.
- **Conflicts that remain:** anti-roll bar diameters (27/16 mm aftermarket vs 25/19 mm Report A); rear track 1576 vs 1577 mm and i3s 1578 vs 1570 mm between BMW documents; i3 motor code IB1P25B vs IB1P23M0; alignment values (A vs B); wheel weights (A vs B); creep in D; 94Ah gross energy 33.2 vs 33.77 kWh; peak-power speed 4775 rpm (chart) vs 4800 rpm (table) for the i3.
- **Resolved by Pass 2 & Pass 3:** weight distribution (48/52, 47/53), steering ratio (14:1), 0–60 mph/km/h, i3s dimensions, i3s peak power at 7000 rpm, base tires on both axles, WLTP vs NEDC-equivalent range, paint and interior lists, **rear brake disc confirmed 280 × 10 mm solid (`#34216861013`), caliper piston sizes confirmed 54 / 34 mm (`#34116860269` / `#34216860005`), and 2013 Euro NCAP 4-star breakdown**.
- **Estimating missing values:** use the spring-rate start in section 4 and refine with corner weights and a bounce test; damper at \~0.3–0.4 critical; calibrate regen from road tests; calibrate acceleration against 7.3 / 6.9 s (0–100 km/h) and 5.1 / 4.3 s (80–120 km/h).

## Prioritized checklist (what you still need to gather)

1. Measure/obtain: ride height, wheel offsets, tire pressure placard, wheel/tire weights.
2. Real-car recordings: motor whine across speeds, AVAS, doors, indicator, chimes, charge port.
3. Decel measurements for lift-off regen (one-pedal) and brake-blend feel.
4. Suspension geometry from workshop data or measurement; spring/damper rates.
5. Brake disc sizes and ABS/DSC behavior.
6. Dashboard/cluster photos for fonts, colors, warning lights.
7. Paint and trim lists for your target year.
8. Torque curve validation by 0–100 test or dyno data.

## Sources

- S1: BMW USA 2019 i3/i3s press release & spec sheet – press.bmwgroup.com/usa/article/attachment/T0285420EN\_US/430486
- S2: BMW Canada 2019MY product guide – press.bmwgroup.com/canada/article/attachment/T0289550EN/421650
- S3: BMW media info 07/2016 (REx) – press.bmwgroup.com/czech/article/attachment/T0259656CS/358544
- S4: BMW 2014 i3 technical data (SI B000114) – bmwtechinfo.bmwgroup.com/sib\_attachments/B000114\_Attachment\_1\_tech\_data.pdf
- S5: BMW Latin America sheet – press.bmwgroup.com/latin-america-caribbean/article/attachment/T0285510EN/415638
- S6: BMW 2013 global press kit – press.bmwgroup.com/global/article/attachment/T0143924EN/222601
- S7: BMW Japan facelift data via openers.jp/en/car/car\_news/1559403
- S8: evkx.net i3 60Ah / 120Ah / i3s pages
- S9: auto-data.net i3 pages
- S10: evspecifications.com, evspecs.org, arenaev.com
- S11: batterydesign.net/bmw-i3
- S12: autopadre.com, caredge.com
- S13: autotijd.be 120Ah weights
- S14: ev-database.uk i3s 120Ah
- S15: BeamNG documentation – shiftLogic electricMotor
- S16: beamng.com forum threads (torque curve, regen) and Updated Shiftlogic resource
- S17: InsideEVs / dpa AVAS articles, Siemens AVAS white paper, t3n/EnBW (regulation)
- S18: carexpert.com.au spec pages
- S19: Autocar, Detroit Bureau REx articles
- S20: bmwblog.com LifeDrive coverage

Added 31 Oct 2026:

- S21: Brembo parts catalogue, BMW i3 (I01) – bremboparts.com/europe/en/catalogue/bmw-i3-i01-electric/000024378-1 (plus winparts/spareto listings)
- S22: koleso.ee BMW i3 I01 wheel and tire data – koleso.ee/en/valuveljed/bmw/i3/254/i01-2017-2022/527
- S23: wheel-dealer fitment pages (alloywheelsdirect.net BMW 427/429 wheels; vehicles.threepiece.us i3 and i3s 2019)
- S24 / S25: two user-supplied research reports (A and B), unsourced; used only where cross-checked

Added 1 Nov 2026:

- S26: BMW Media Information 11/2018, technical specifications i3 / i3s 120Ah (with torque/power charts) – press.bmwgroup.com/global/article/attachment/T0284828EN/421721/
- S27: BMW i3 / i3s brochure, Nordic market 2020 – bmw.dk/content/dam/bmw/marketNORDICS/common/Downloads/Kataloger/BMW\_katalog\_I01.pdf
- S28: Green Car Reports, 2018 BMW i3s first drive (7 Mar 2018) – greencarreports.com/news/1115638\_2018-bmw-i3s-first-drive-review-sportier-and-nearly-as-efficient
Added 29 Nov 2026 (Pass 3):

- S29: Skruvat.no – OEM/TRW front brake caliper spec for BMW i3 (I01), BMW `#34116860269` (54.0 mm single piston)
- S30: Mekster.no – ABS rear EPB brake caliper spec for BMW i3 (I01), BMW `#34216860005` (34.0 mm single piston)
- S31: UroTuning.com – Dynamic Friction rear brake rotor listing for BMW i3 (I01), BMW `#34216861013` (280 × 10 mm solid)
- S32: Euro NCAP 2013 BMW i3 test results (4 stars: 86% adult, 81% child, 57% pedestrian, 55% safety assist; corrected from a 5-star misreport in Pass 3)
- S33: BMWBLOG (Mar 2020) – "What is the difference between the BMW i3 and the i3s?" (ARB, lowering, tuning)
- S34: mybmwi3.com forum – user tests of i3 AVAS sound fading out around ~20 mph (~32 km/h)
- S35: Reddit r/BMWi3 (2014) – owner discussion of regen braking and brake-light activation

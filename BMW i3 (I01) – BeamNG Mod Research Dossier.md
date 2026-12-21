# BMW i3 (I01) – BeamNG Mod Research Dossier (Updated, Pass 6)

*Compiled 31 Oct 2026, updated 20 Dec 2026 · Default target: 2019–2022 i3 120Ah and i3s 120Ah (REx & SA 330 Sports Package noted) · Confidence: **High** = official BMW / type-approval, **Medium** = reputable third party, **Low** = estimate, derived or single-source*

**Coverage note (read first):** Sections 1–4, the AVAS part of 7, and 9 are backed by BMW press/tech documents and spec databases. Sections 5, 6 and 8 are lighter. Source keys \[S#\] are at the bottom.

**Update history:** Pass 2 (1 Nov) added BMW Media Information 11/2018 (S26) and the 2020 brochure (S27). Pass 3 (29 Nov) added OEM brake parts data and the 2013 Euro NCAP result (4 stars). **Pass 4 (18 Dec 2026)** merges a second, independent research report (“Report C”, S36–S50) that targeted the open items. Rules used in the merge:

1. BMW official numbers (S26/S27) beat everything, including Report C.
2. Report C overrides earlier Pass 1–3 values only where the dossier had a gap or a conflict.
3. Report C values were **not opened by me**; they are tagged *(R-C)* and carry its own stated source tier.
4. Where Report C contradicts BMW’s sheet, the dossier value is kept and the disagreement is noted.

**What changed in Pass 4:** cluster size settled (5.7 in); max motor speed anchored (about 11,400 rpm i3, at least 11,670 rpm needed for i3s); 94Ah gross energy settled (33.2 kWh); wheel weights partly settled by wheel style; no creep in D; regen decel estimates added; brake-light rule clarified as regulatory; AVAS speed bands added; instrumented braking/skidpad targets added; motor codes reconciled; anti-roll bar diameters downgraded to **unverified** (earlier catalog values are suspect); spring geometry and derived rate windows added; alignment adjustability added.

**Pass 5 (18 Dec 2026, later)** merges a fourth report (“Report D”, S51–S60) and the owner’s own notes. Report D opened ETK mirror pages, tire catalogs, BMW’s German 10/2018 and UK 05/2020 brochures, ORNL’s i3 motor benchmark and parts catalogs. RealOEM, BMW PressClub and the body pages of the BMW training PDFs stayed blocked or unreadable. By decision of the owner, values from non-BMW sources are accepted and labelled with their source tier instead of being re-verified. Where Pass 5 differs from an older cell, **Pass 5 wins**; the sections below were corrected where they conflicted.

**Pass 6 (20 Dec 2026)** incorporates primary Tier A OEM documentation from a late-LCI (2021) EU-spec BMW i3 120Ah (`8P21`): an EU type-approval registration certificate (`S61`), a factory build specification (`S62`), and the OEM door-jamb tire-pressure placard `BMW 6895913` (`S63`). **What changed in Pass 6:** 120Ah LCI cold tire pressures updated to **`2.5 / 2.8 bar` (`36 / 41 psi`)** normal and **`2.7 / 3.0 bar` (`39 / 44 psi`)** full load; **19-inch `5Jx19 ET28` rehabilitated as an official BMW OEM M+S winter wheel offset** (alongside `ET43`, load index `88Q XL`); **12 V auxiliary battery confirmed as 20 Ah AGM (`A020`)**; `IB1P25B` motor code and `75 kW` continuous electric rating confirmed at Tier A; standard `8P21` i3 120Ah confirmed factory-configurable with `0330 Sports Package` + `026N` 20" Style 431 wheels (i3s chassis and wheel/tire fitment paired with the 125 kW / 150 km/h drivetrain).

## Pass 6 additions (S61–S63, Primary EU Type-Approval & OEM Placard Data)

| Item | Finding | Source / Confidence |
| --- | --- | --- |
| `0330 Sports Package` on standard `8P21` i3 120Ah | Confirms the standard 125 kW / 250 Nm / 150 km/h `8P21` i3 120Ah (`1270 kg` DIN, `1710 kg` GVW, `770 / 965 kg` max axle loads) was factory-available with `0330 Sports Package` (`-10 mm` sport suspension, stiffer front ARB, gloss-black wheel-arch flares) and `026N` 20" Style 431 staggered wheels (`175/55 R20 89T XL` `5.5Jx20 ET33` front / `195/50 R20 93T XL` `6.0Jx20 ET39` rear) | S61, S62 – Tier A, High |
| Cold tire pressures (`BMW 6895913`, 120Ah LCI) | **2.5 bar front / 2.8 bar rear (36 / 41 psi)** normal load (2 persons); **2.7 bar front / 3.0 bar rear (39 / 44 psi)** full load (4 persons). Applies across all factory-listed 19" and 20" sizes (`155/60 R20 80Q`, `155/70 R19 84Q`, `155/70 R19 88Q M+S XL`, `175/55 R20 89Q/89T XL`, `175/60 R19 86Q`, `195/50 R20 93T XL`). Supersedes the earlier 2.3 / 2.8 bar (60Ah/94Ah) figure for 120Ah | S63 – Tier A, High |
| Winter wheel fitment & `ET28` rehabilitation | EU type-approval wheel list explicitly approves `155/70 R19 88Q M+S XL` on **both** `5Jx19 ET28` (wide-arch i3s / `0330` winter rim) and `5Jx19 ET43` (standard i3 rim). **Rehabilitates `ET28`**, previously discarded as a Report B error. Geometry note: when `5Jx19 ET43` is fitted to a wide-arch `0330` / i3s body, the outer tire face sits `20 mm` front / `24 mm` rear further inward than `Style 431` 20" `ET33/ET39` | S61 – Tier A, High |
| 12 V auxiliary battery & HVAC refrigerant | **12 V 20 Ah AGM** auxiliary battery (BMW option/spec code `A020`, closing the 12 V system gap); heat-pump / A/C refrigerant **R1234yf** (`08R9`) | S62 – Tier A, High |
| EU type-approval powertrain & mass confirmations | `P5 = IB1P25B`, `P2/A26 = 75 kW` continuous electric rating, `T = 150 km/h`, `G = 1270 kg` DIN unladen, `F1/F2 = 1710 kg`, `N = 770 / 965 kg`, `V9 = Alternativ/2018/1832AX` (WLTP) | S61 – Tier A, High |

## Readiness for a realistic BeamNG model

The data is about 70 % complete for a plausible, recognisable i3 and about 55–60 % for handling you can compare with the real car, because the suspension is mostly estimated.

| Area | Readiness | Still missing | Risk if it stays wrong |
| --- | --- | --- | --- |
| Body, dimensions, mass, axle split | \~95 % | i3s rear track (1570 or 1578 mm) | Negligible; the difference is 8 mm. Use 1578 |
| Powertrain | \~80 % | i3s torque shape between 4500 and 7000 rpm, i3s rpm limit, roll-off above the peak | Only changes acceleration above about 100 km/h |
| Brakes | \~75 % | Front/rear bias, ABS/DSC thresholds, brake blending | Wrong bias changes lock-up order and stability; target 35.5 m from 100 km/h |
| Wheels and tires | \~70 % | Grip, cornering stiffness, rolling resistance, weights of wheel Styles 427–429 and 431 | Tall, narrow tires set the understeer limit; tune to the 0.77–0.80 g skidpad target |
| Suspension | \~40 % | Spring rates, ARB diameters, damper curves, alignment, motion ratios, CG height, corner weights | Largest risk: ride height, pitch and roll, understeer/oversteer balance (ARB stiffness scales with diameter to the 4th power), turn-in and straight-line stability |
| Regen and electrical | \~60 % | Decel curve, brake-light threshold, brake blending, battery limits, REx trigger | Feel when lifting off; little effect on performance |
| Interior, cluster, sound | \~40 % | Cluster resolution, fonts, measured sound | Immersion only |

**How to cope with the gaps:** calibrate against fixed targets: 0–100 km/h in 7.3 / 6.9 s, 80–120 km/h in 5.1 / 4.3 s, 100–0 km/h in 35.5 m, skidpad about 0.78 g, axle split 48/52 and 47/53, ride frequency about 1.3 Hz front and 1.5 Hz rear. Spring rate can be measured on the real car with calipers and a coil count (k = G·d⁴ / 8·D³·Na, G = 80,000 N/mm²); so can the front ARB diameter. A spring-rate error of ±20 % is noticeable but tunable; the front/rear roll balance is the part to watch.

## Pass 5 additions (S51–S60)

**Tires, unmounted (Bridgestone Ecopia EP500, catalog values, Tier C, Medium):**

| Size | Weight (kg) | Notes |
| --- | --- | --- |
| 155/70R19 84Q | 7.3–7.4 | 16.32 lb (CARiD), 16 lb (TireSize); 500 kg max load; 753 rev/mi; OD 27.6 in |
| 175/60R19 86Q | 7.7 | 17 lb; 530 kg max load; 764 rev/mi; OD 27.3 in |
| 155/60R20 80Q | 7.3 | 16 lb; 762 rev/mi; OD 27.3 in |
| 175/55R20 89T XL | 7.7 | 17 lb; the 85Q SL / 89Q XL variants are listed at 8.2 kg (18 lb); 756 rev/mi; OD 27.6 in |
| 195/50R20 93T XL | 9.5 | 21 lb (TireSize), 9.53 kg (Megahjul); 650 kg max load; OD 27.7 in |

The catalog diameters match the nominal diameters in section 4. Derived wheel plus tire mass per corner (wheel weights from section 4, 19-inch Style 428 single-source): Style 428 about 15.6 kg front and 16.4 kg rear; Style 430 about 16.4 kg front and 17.0–17.5 kg rear. The i3s Style 431 wheel weight is still unknown. These sums exclude hub, brake and upright.

**Wheel and tire pairing by style (BMW German catalog 10/2018, pp. 10 and 26–27, Tier A):** Style 427: 5J×19 with 155/70R19 on both axles. Styles 428 and 429: 5J×19 155/70R19 front, 5.5J×19 175/60R19 rear. Style 430: 5J×20 155/60R20 front, 5.5J×20 175/55R20 rear. Style 431 (i3s): 5.5J×20 175/55R20 front, 6J×20 195/50R20 rear.

**Other items:**

| Item | Finding | Source / Confidence |
| --- | --- | --- |
| Brake master cylinder | BMW **34336858912** (alternate 34336858911), 0.531 kg, fits all I01 and LCI variants. Bore **23.8 mm** from the Bosch 0 204 800 000 cross-reference (aftermarket). Replaces the earlier tentative 25.4 mm | LLLParts / Leebmann24 (ETK mirrors) – High for part number; bore Medium |
| Brake booster | Vacuum-assisted with a dedicated vacuum supply (pre-LCI training table of contents). Booster part number not found | S54 – Medium |
| Front stabiliser bar | BMW **31 35 6 799 091**, fits i3 60/94/120Ah and 120Ah REx (8P21, 8P22, 8P41). The i3s sport bar is not listed on that page; a second front bar for 8P42 was seen but its page was blocked. Diameter not published | S58 – Medium; diameter Gap |
| ARB diameter lead of 22 mm | **Discard.** It came from a Delphi bushing (TD994W) that fits a 2006–2011 Kia Rio / Hyundai Accent | S58 – High (refutation) |
| Rear stabiliser bar | Existence not confirmed. BMW’s 03/2018 catalog names only a front stabiliser for the sport suspension | S40 – Medium |
| Loaded axle weights | 1,420 kg total, 680 kg front (about 48 / 52; rear derived 740 kg), i3s 120Ah, loaded car, via an EV database citing a scale test | S60 (EV-Database aggregator) – Low–Medium |
| Aftermarket references (not OEM) | Lowering springs: Eibach Pro-Kit E10-20-039-01-22 (10–20 mm), AST (15–25 mm), AC Schnitzer (about 20 mm); KW V3 352200EL (25–45 mm) with a TUEV axle-load envelope of 770 kg front / 980 kg rear. Evolve/Bilstein UK dampers: two years of i3s development, no specs published | Catalog pages – Medium |
| Rear track | i3: **1576 mm** in BMW’s 09/2018 spec table. i3s: spec table not opened; the 10/2018 German catalog drawing shows 1577 (i3) and 1570 (i3s); the UK brochure says only “+40 mm” wider track; Wikipedia cites 1592 / 1578. Keep 1578 | S52, S53, S56 – Medium |
| Motor electrical data | 12 poles (6 pole pairs); DC link 250–400 V; max phase current 400 A; open-circuit voltage 275 V peak at 11,400 rpm (2016 pre-LCI car) | ORNL / U Buffalo – Tier B, High |
| Motor efficiency | Above 94 % between about 2,500 and 9,000 rpm at torques above about 125 Nm; inverter 88–99 %; combined above 90 %; locked-rotor peak about 530 Adc at 250 Nm with torque linear in current | S57 – Tier B, High |
| Motor speed anchors | Max speed 11,400 rpm (TU Graz / MDPI 2025, Table 1). BMW’s German catalog confirms i3 peak power at 4,800 rpm, i3s 135 kW at **7,000 rpm**, nominal 75 kW at 4,800 rpm for both. No numeric torque table above the peak exists in the sources | S52, S57 – High |
| Accelerator pedal zones | The 2021 EU manual’s quick guide lists three zones: deceleration (regen), coasting (“Segeln”) and acceleration / constant speed. An earlier paper reported no coasting below about 6 km/h on an early car | S60 – Medium |
| DSC | Integrated in the DSC unit (no separate ICM), uses wheel speeds, steering angle and yaw rate; cannot be fully switched off in normal driving (pre-LCI training, pp. 82–85). **Owner report, not BMW wording:** in roller (dynamometer) mode DSC and ABS are off. BMW’s training lists a brake test stand section (p. 57) whose text is unreadable | S54 – High; roller mode Low |
| Steering electronics | 12 V window 9–16 V, Nexteer rack, angle calibration thresholds at <18 km/h and <60 km/h (pre-LCI) | S54 – High |
| REx | Hold State of Charge can only be activated below 75 % SOC (2016 UK guide, Medium); US 2019 cars reportedly need coding to expose it (forum, Low). Auto-start SOC not found; one US road-test blog reports about 6.5 % (uncorroborated, Low). Tank 9 L, filler in the right front fender, tank is vented before refuelling | S54, S60 – Medium/Low |
| Cluster states (pre-LCI) | Active gear green, ready blue, off orange, 5-segment SOC bar, regen arrow reversed with the text CHARGE. LCI not verified. UK brochure: dynamic brake lights standard, third brake light in the spoiler | S53, S54 – High (pre-LCI) |
| Charging | US: AC 1.2 kW (1-phase standard), 7.4 kW optional, DC 50 kW. EU: 11 kW 3-phase. ADAC 0–100 % takes 192 min at 11 kW; an EV database measured 4 h 15 min. DC: 49 kW peak, about 46–47 kW average over 10–80 % in about 36 min, sharp taper above 80 % | S55, S60 – Medium |
| 120Ah pack | Only the cell modules changed; the 94Ah trough carried over; start of production 11/2018; footprint about 1,660 × 964 × 174 mm | S55 – Medium |
| i3s instrumented tests | None by ADAC or Motor Trend, none found elsewhere; only BMW’s claims (0–100 in 6.9 s, 160 km/h) | S51 – Medium |

## One-page summary (2019 i3 120Ah / i3s 120Ah)

| Parameter | i3 120Ah | i3s 120Ah | Unit | Source/Confidence |
| --- | --- | --- | --- | --- |
| Length / width / height (roof fin) | 4011 / 1775 / 1598 | 4006 / 1791 / 1590 | mm | S26 – High |
| Wheelbase | 2570 | 2570 | mm | S26 – High |
| Track front / rear | 1571 / 1576 | 1592 / 1578 (see conflict note, section 1) | mm | S26 – High; i3s rear Medium |
| Overhang front / rear | 715 / 726 | 714 / 722 | mm | S26 – High |
| Ground clearance | 139 | 131 (BMW: sport suspension is 10 mm lower) | mm | S26, S27 – High |
| Unladen weight EU (incl. 75 kg driver) / DIN | 1345 / 1270 | 1365 / 1290 | kg | S26 – High |
| Unladen axle load front / rear | 48 / 52 | 47 / 53 | % | S26 – High |
| Cd × frontal area | 0.29 × 2.38 | 0.30 × 2.41 | – / m² | S26 – High |
| Peak power / torque | 125 kW / 250 Nm | 135 kW / 270 Nm | – | S26, S27 – High |
| Peak-power speed | 4775 (diagram) / 4800 (table) | 7000 | rpm | S26, S27 – High |
| Torque plateau | 0–4775 | 0–4500 | rpm | S26 diagram – High |
| Rated output | 75 kW at 4800 (R-C: a 30-minute rating, unverified) | 75 kW at 4800 | – | S26 – High |
| Max motor speed | \~11,400 | not published; at least 11,670 needed for 160 km/h | rpm | S39 (R-C) – Medium; i3s derived |
| Fixed gear ratio | 9.665:1 | 9.665:1 | – | S26 – High |
| 0–100 km/h | 7.3 | 6.9 | s | S26 – High |
| 0–60 km/h | 3.8 | 3.7 | s | S26 – High |
| 80–120 km/h | 5.1 | 4.3 | s | S26 – High |
| 0–60 mph | 7.2 | 6.8 | s | S1, S28 – High/Medium |
| 100–0 km/h (instrumented) | 35.5 (ADAC 2019) | not found | m | S37 (R-C) – Medium |
| Top speed (electronically limited) | 150 | 160 | km/h | S26 – High |
| Battery gross / net / voltage | 42.2 / 37.9 / 352 | same | kWh / V | S26 – High |
| Max recuperation | up to 50 | up to 50 | kW | S26 – High |
| Range, NEDC-equiv. / WLTP / BMW ‘practical’ | 359 / 285–310 / up to 260 | 330–345 / 270–285 / up to 260 | km | S26 – High (provisional) |
| EU consumption (NEDC-equiv.) | 13.1 | 14.0–14.6 | kWh/100 km | S26 – High |
| Charging, 0–80% | DC 50 kW ≈45 min; AC 11 kW ≈3.1 h | same | – | S26 – High |
| Steering | EPS, 14:1 | EPS, 14:1 (own sport torque map) | – | S26, S27 – High |
| Standard tires / rims | 155/70R19 on 5J×19, both axles | 175/55R20 on 5.5J×20 front, 195/50R20 on 6J×20 rear | – | S26 – High |
| Instrument cluster | 5.7 in colour TFT | same | – | S38 (R-C, BMW NZ sheet) – High |

## 0. Variant list and what to model

| Variant | Years | Battery (gross/net) | Output | Notes | Model it? |
| --- | --- | --- | --- | --- | --- |
| i3 60Ah (+REx) | 2013–2016 | \~22 / 18.8 kWh | 125 kW / 250 Nm | DIN 1195 kg (BEV); original small cell | Optional, earlier-year config |
| i3 94Ah (+REx) | 2016–2018 | **33.2 / 27.2 kWh** (33.77 is not supported; BMW 11/2017 sheet and 94 Ah × 353 V agree on 33.2) | 125 kW / 250 Nm | DIN \~1245 kg BEV; 1365 kg REx | Optional |
| i3s 94Ah (+REx) | late 2017–2018 | 33.2 kWh | 135 kW / 270 Nm | Wider track/fenders, sport suspension | Optional |
| **i3 120Ah** | 2019–2022 | **42.2 / 37.9 kWh** | **125 kW / 250 Nm** | Final BEV generation (`8P21`); also factory-available with `0330 Sports Package` (i3s suspension, flares & 20" Style 431 wheels on the 125 kW / 150 km/h drivetrain, S61/S62) | **Yes – base (+ Sport Package config)** |
| **i3s 120Ah** | 2019–2022 | **42.2 / 37.9 kWh** | **135 kW / 270 Nm** | Wider body, sport suspension, 20-inch staggered wheels | **Yes – sport config** |
| i3 / i3s 120Ah REx | 2019–2022 | same | same + 28 kW generator | Heavier (+\~140 kg US); Cd \~0.30. REx was discontinued in the EU for 120Ah but continued in the US (8P43/8P83) through 2021 (R-C) | **Yes – as a config** |
| Regional versions | – | – | – | Not catalogued (Japan, China, UK). Only a Japan facelift sheet was found \[S7\] | Decide after base car is done |

Production ended July 2022 (ArenaEV, Medium). **Recommendation:** build one 2019+ body (facelift front end) with three configs: i3 120Ah, i3s 120Ah (wider body/track, 20-inch wheels) and a REx option. Earlier battery sizes only change mass, capacity and range.

## 1. Dimensions and body

| Parameter | Value (i3 / i3s) | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Length | 4011 / 4006 | mm | S26 – High |
| Width excl. mirrors | 1775 / 1791 | mm | S26 – High |
| Width incl. mirrors | 2039 (i3); i3s not found | mm | S9, S8 – Medium |
| Height (with roof fin) | 1598 / 1590 | mm | S26 – High |
| Wheelbase | 2570 / 2570 | mm | S26 – High |
| Track front / rear | 1571 / 1576 (i3) and 1592 / 1578 (i3s). See conflict note below | mm | S26 – High (i3); i3s rear Medium |
| Overhang front / rear | 715 / 726 and 714 / 722 | mm | S26 – High |
| Ground clearance | 139 / 131. BMW’s 03/2018 catalog says the i3s sport suspension sits 10 mm lower (S27, S40) | mm | S26, S27 – High |
| Unladen weight EU / DIN | 1345 / 1270 and 1365 / 1290 (EU includes 75 kg driver) | kg | S26 – High |
| Max permissible weight / payload | 1710 / 440 and 1730 / 440 | kg | S26 – High |
| Max axle load front / rear | 770 / 965 and 770 / 980 | kg | S26 – High |
| Unladen axle load front / rear | 48 / 52 and 47 / 53 (BMW marketing calls it ‘ideal 50:50’) | % | S26, S27 – High |
| Drag coefficient / frontal area | 0.29 / 2.38 and 0.30 / 2.41 | – / m² | S26 – High |
| Turning circle | 9.86 / 10.31 (ADAC: about 10.0 / 10.3) | m | S26 – High; ADAC Medium |
| Luggage volume | 260–1100 | L | S26 – High |
| Doors / seats | 5 / 4 | – | S26 – High |

**Rear-track conflict (i3s):** the dossier keeps 1578 mm from BMW’s 11/2018 sheet (S26). Report C could not confirm it and points out that 1578 mm also appears in open sources as the pre-LCI i3 overall height; it found an unlabelled string “1570 1592 1586 1791” on BMW’s 11/2017 i3s dimension drawing. Treat i3s rear track as **Medium, verify against the i3s column of S26** (the standard i3 value of 1576 is confirmed by both).

**Construction (BMW LifeDrive):** passenger cell (‘Life module’) is carbon-fibre-reinforced plastic (CFRP); the ‘Drive module’ is essentially all aluminium and carries battery, motor, suspension and the crash structure; outer skin is injection-molded thermoplastic panels; modules are bolted and bonded; instrument-panel carrier is magnesium (S6, S20). The CFRP cell’s stiffness is why no B-pillar is needed; the doors are opposing ‘coach’ doors with the rear doors hinged at the back.

**Do not use** the 50,000 Nm/° figure that circulates for ‘carbon chassis stiffness’: Report C notes it belongs to the BMW i8, and 38,200 Nm/° is an Audi A8. **No I01 torsional stiffness number has been found.**

**Crash-behavior implications (Euro NCAP 2013 + engineering inference):** the i3 earned **4 of 5 stars** (86% adult, 81% child, 57% pedestrian, 55% safety assist), docked for pedestrian bonnet-edge/A-pillar stiffness, rear seatbelt reminder and weak chest protection in the severe side-pole test, with maximum points in the side-barrier impact. The aluminium Drive module absorbs energy, so front/rear rails and the motor/battery frame should crumple progressively. The CFRP cell should be very stiff and, when overloaded, crack or delaminate rather than bend. Thermoplastic skin panels should flex and spring back under light loads and pop off or crack under heavy ones. The battery floor should be the stiffest, lowest mass in the model.

## 2. Powertrain (electric)

| Parameter | Value (i3 / i3s) | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Motor type | Hybrid synchronous (permanent-magnet), 6 pole pairs (R-C), integrated power electronics, charger and generator (regen) function; rear-mounted | – | S26 – High; pole pairs Medium |
| Motor code | **IB1P25B** confirmed on EU type-approval documentation (`P5`, S61). **IB1P25B and IB1P23M0 appear to be the same unit.** ADAC/KBA list IB1P25B; Auto Motor und Sport and a VIN-checked 2019 i3s dismantler listing use IB1P23M0. Report C maps both to BMW OE 12358629034 (also 12377626081 / 12377626083); Report A listed 12 35 5 A07 A83. Part-number difference is a small unresolved loose end | – | S61 – High (`IB1P25B`); R-C – Medium |
| Peak power | 125 / 135 | kW | S26 – High |
| Peak torque (from 0 rpm) | 250 / 270 | Nm | S26 – High |
| Speed of peak power | 4775 (diagram) or 4800 (table) / 7000 | rpm | S26, S27 – High |
| Torque plateau | 250 Nm to 4775 rpm / 270 Nm to 4500 rpm | rpm | S26 diagram – High |
| Rated output | 75 (102 hp) at 4800, both cars. Confirmed as EU ECE R85 30-minute continuous electric rating on EU type-approval paperwork (`P2` / `A26 = 75 kW`, S61) | kW | S26, S61 – High |
| Max motor rpm, i3 | **\~11,400.** Report C says it appears in ten academic papers/theses (e.g. MDPI 1996-1073/16/4/1657); no BMW source. My own check: 150 km/h on 155/70R19 gives \~11,000 rpm at the limiter | rpm | S39 (R-C) – Medium |
| Max motor rpm, i3s | **Not published.** Geometry: 160 km/h on 195/50R20 (703 mm) needs about 11,670 rpm (about 11,900–12,000 under loaded rolling radius). A hard 11,400 rpm limiter would cap the i3s near 156 km/h | rpm | Derived – Medium |
| Electrical frequency | f = 0.1 × rpm Hz (6 pole pairs). Useful for motor-whine pitch | Hz | Derived from pole count – Medium |
| Single-speed ratio | 9.665:1 (two-stage helical) | – | S26 – High |
| Top speed (limited) | 150 / 160 | km/h | S26 – High |
| Eco Pro+ | Accelerator detent around 56 mph that can be pushed through; Eco Pro detent adjustable 50–80 mph | mph | S28 – Medium |
| 0–100 km/h | 7.3 / 6.9 | s | S26 – High |
| 0–60 km/h | 3.8 / 3.7 | s | S26 – High |
| 80–120 km/h | 5.1 / 4.3 | s | S26 – High |
| 0–60 mph | 7.2 / 6.8 (REx i3s 7.6 in one test) | s | S1, S28 – High/Medium |
| 60–100 km/h (ADAC, 2019 i3 120Ah) | 3.8 | s | S37 (R-C) – Medium |
| Power-to-weight (DIN) | 10.2 / 9.6 | kg/kW | S26 – High |
| Max recuperation | up to 50 | kW | S26 – High |

**Torque / power curve:** BMW’s 11/2018 sheet (S26) holds a chart for each car, but my text extraction only returned labels. Anchors are official; points marked Low are interpolation. Report C also could not find a digitised curve. For exact shapes, open the PDF and trace the chart.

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

(i3: constant 125 kW above 4775 rpm. i3s: power rises linearly from 127 kW at 4500 rpm to 135 kW at 7000 rpm, then constant power assumed.) **Disagreement:** Report C instead places the i3s corner at 4775 rpm too, because 270 Nm × 500 rad/s = 135 kW. That arithmetic is true, but BMW’s own chart and sheet put the i3s peak power at 7000 rpm, so the dossier keeps the BMW-based curve. Until someone traces the chart, the i3s shape between 4500 and 7000 rpm is a Low-confidence interpolation.

**Regen / one-pedal behavior:**

| Item | Finding | Source/Confidence |
| --- | --- | --- |
| Max regen power | up to 50 kW | S26 – High |
| Creep in D | **None.** The car does not creep; confirmed by ADAC 2019 120Ah test and the TU Eindhoven EVS28 one-pedal paper. (Resolves the earlier A/B conflict) | R-C – Medium/High |
| Low-speed behavior | Lift-off braking continues to a full stop (ADAC: brakes to standstill); no fade-out speed | R-C – Medium/High |
| Lift-off decel vs speed | About 0.75 m/s² at 100 km/h and 1.25–1.75 m/s² below 60 km/h. The paper labels these as estimates from an early test car; coasting unavailable below about 6 km/h | R-C (EVS28) – Low/Medium |
| Brake-light threshold | EU/UN R13-H rule: mandatory above 1.3 m/s², optional 0.7–1.3, prohibited below 0.7. This is the regulation, **not BMW’s calibration**; the i3’s actual threshold lies somewhere in that band and is not found | R-C – regulatory High, i3 value Gap |
| Brake blending | Not documented. Treat as a tunable parameter | Gap |

**REx variant:**

| Parameter | Value | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Engine | 647 cc in-line 2-cylinder, 4 valves/cyl, BMW Motorrad scooter-derived. Engine code W20K06A / W20K06U0 (R-C); some dismantler listings wrongly attach the motor code to it | – | S3, S19 – High/Medium |
| Bore × stroke | 79 × 66 | mm | S3 – High |
| Power | 28 kW (38 PS) at 5000 rpm | – | S3 – High |
| Torque | 56 Nm at 4500 rpm | – | S7 – High |
| Compression | 10.6:1 | – | Medium |
| Fuel tank | 9 L (≈2.4 US gal; tank in front section) | L | S3, S19 – High/Medium |
| Role | Drives a generator only; no mechanical link to wheels; sits next to the motor over the rear axle | – | S19 – Medium |
| Trigger point | Low state-of-charge; exact SOC threshold differs between US and EU and with ‘hold SOC’ options – **not found** (both passes) | – | Gap |
| Charge-sustaining penalty | About +0.9 s on 0–60 mph versus charge-depleting (Car and Driver, 94Ah-era cars) | s | S41 (R-C) – Medium |

## 3. Battery and electrical

| Parameter | Value | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Gross / net energy (120Ah) | 42.2 / 37.9 | kWh | S26 – High |
| Gross / net energy (94Ah) | 33.2 / 27.2 | kWh | BMW 11/2017 sheet (R-C) – High |
| Nominal voltage / capacity | 352 / 120 | V / Ah | S26 – High |
| Cells | 96 prismatic, 96s1p, 8 modules × 12 cells | – | S1, S11 – High |
| Cell | Samsung SDI 120 Ah, NCM622 | – | S10, S11 – Medium |
| Pack mass | **Conflict:** 274 kg chosen (ADAC catalog, fed from BMW data) over 278 kg (batterydesign.net, no primary source) and 290 kg (reseller listing). 94Ah pack 256 | kg | Medium |
| Pack location | Under the floor between axles, inside the aluminium Drive module | – | S27, S11 – High |
| Max DC charge | 50 (≈49 kW observed peak) | kW | S26, S14 – High/Medium |
| AC charge | 11 kW (EU, 3-phase); 7.4 kW (US) | kW | S26, S1 – High |
| Charge times, 0–80% | DC ≈45 min; 11 kW ≈3.1 h; 3.7 kW ≈9.4 h; 2.4 kW household ≈15 h | – | S26 – High |
| Max discharge power | ≈ motor peak 125–135 kW plus auxiliaries; no battery-specific limit or SOC/temperature derating curve found | kW | Low |
| EPA range | 153 | mi | S1 – High |
| Range, NEDC-equivalent | 359 (i3) / 330–345 (i3s) | km | S26 – High |
| Range, WLTP | 285–310 (i3) / 270–285 (i3s) | km | S26 – High (provisional) |
| BMW practical range (20 °C, Comfort) | up to 260 | km | S26 – High |
| EU consumption (NEDC-equiv.) | 13.1 (i3) / 14.0–14.6 (i3s) | kWh/100 km | S26 – High |
| Derived consumption | 37.9 kWh over 260 km ≈ 146 Wh/km; over a realistic \~225 km ≈ 168 Wh/km (≈270 Wh/mi) | Wh/km | Low (derived) |
| Thermal management | Active battery cooling standard; battery heating only with seat-heating option (`0494`); best near \~20 °C; heat pump optional (`04T9`, uses R1234yf `08R9`) | – | S27, S62 – High |
| 12 V system | **12 V 20 Ah AGM auxiliary battery** (BMW VIN option code `A020`) | Ah | S62 – High |

## 4. Chassis, suspension, steering, brakes

| Parameter | Value | Unit | Source/Confidence |
| --- | --- | --- | --- |
| Front suspension | Aluminium single-joint MacPherson strut with anti-dive geometry, coil springs, anti-roll bar | – | S26 – High |
| Rear suspension | Aluminium five-link axle (toe link, camber link, trailing link) mounted directly to the Drive module, coil springs | – | S26 – High; links R-C Medium |
| i3s sport suspension | 10 mm lower, firmer springs and dampers, **a front stabiliser** (BMW 03/2018 catalog mentions no rear one), own steering torque map; wide arch trims | mm | S27, S40 – High (qualitative) |
| **Spring rates, OEM** | **Not published anywhere found.** BMW picks springs by VIN from option weights (REx, roof, heat pump, sport) | N/mm | Gap |
| Front spring geometry (OE-replacement, standard) | Wire d = 10.5 mm; OD 116–117 mm; free length 306–323 mm; 5.7 total coils (Eibach R23220, Sachs 993 624, KYB, Monroe SP4631). Heavier spec: d = 10.8 mm, L = 313 mm (Eibach R23219) | mm | S42 (R-C, Autodoc catalog) – Medium; aftermarket |
| Rear spring geometry (OE-replacement, four variants) | d = 10.0–11.0 mm; OD about 105 mm; L = 304–354 mm; 6.5–7.5 coils (Eibach R23221–R23224) | mm | S42 (R-C) – Medium; aftermarket |
| **Derived spring-rate windows** | Front **21–27 N/mm** (midpoint about 24); rear **20–39 N/mm** across variants (60Ah BEV up to REx/sport). Calculated with k = G·d⁴ / (8·D³·Na), G = 80,000 N/mm², Na = Nt − 1 to Nt − 2; OD and active coils partly assumed. The dossier’s own earlier estimate (front \~21, rear \~39) lies inside these windows | N/mm | **Low – derived windows, not data** |
| **Spring rates, placeholder for jbeam** | Front \~24, rear \~30 N/mm at the spring (i3). i3s: add roughly 10–15%. Tune against ride height and a bounce test. Ignore BC Racing coilover 39.2 N/mm (aftermarket) | N/mm | **Placeholder** |
| Aftermarket lowering springs (reference only) | Eibach Pro-Kit front d = 11.2 mm, L = 255 mm; H&R 28780-1/-2 lowers about 20 mm front / 30 mm rear | – | S42 (R-C) – Medium; not OEM |
| Dampers | Gas-pressure twin-tube; front strut with top pin, rear spring-bearing damper. OE-replacement refs: Bilstein B4 22-240057 / 22-240064 (front), 19-240084 (rear), Sachs 317 585; BMW rear 33 52 6 852 231/232 and 33 52 6 867 527/528 (R-C). **Piston/rod diameter, stroke and force-velocity curves: not found.** Generic start: rebound about 3× compression at high piston speed, damping about 0.3–0.4 critical | – | S43 (R-C) – Medium; curves Gap |
| Front bump stop | PUR buffer about 75 mm long, 72 mm wide, 0.070 kg (Febi 179915; BMW kit 31 33 6 857 729). Engagement travel and rate: not found | – | S42 (R-C) – Medium |
| **Anti-roll bar diameter** | **UNVERIFIED.** Catalog values 27/16 mm (i3) and 28/18 mm (i3s) (S33) and Report A’s 25/19 and 28/20 mm all conflict. Report C traced the 25/19 and 28/20 mm figures to non-I01 bars (E30 and F-series) in unfiltered catalog pages, so **both sets are suspect**. Only the front bar part number is confirmed: **BMW 31 35 6 799 091** (no diameter published). BMW’s catalog suggests the i3s gets a stiffer front bar and does not mention a rear bar upgrade. Front link: 31 30 6 862 857/858, 235 mm | mm | Low; part number High |
| ARB placeholder for jbeam | i3 about 27 front / 16 rear; i3s about 28 front / 18 rear (front-biased for understeer balance). Replace once measured with calipers | mm | **Placeholder** |
| Alignment (factory) | Caster and toe: **not found.** Report A (+5.5° caster, +0.18° toe, rear camber −1.67°) and Report B (\~+7°, \~0°) still conflict. Confirmed (R-C, repair manual, Medium): **rear camber is adjustable by an eccentric bolt; front camber is not adjustable** without knuckle replacement. Single forum posts quoting front camber about −0°20' (i3) / −0°30' (i3s) and rear about −1.6° to −1.75° are excluded as uncorroborated | deg | Gap / Low |
| Alignment placeholder | Front camber about −0.5°, caster about +5.5°, toe about 0; rear camber about −1.7°, toe about +0.1°. Mark as estimates | deg | **Placeholder** |
| Suspension kinematics | Motion ratios, roll-centre heights, unsprung mass and bushing rates: **not found** in SAE/ATZ/university sources searched. Unsprung 32/40 kg per corner and ratios 0.96/0.84 are still estimates | – | Gap |
| Steering | EPS, ratio 14:1 both cars; Sport mode heavier, Eco/Comfort lighter | – | S26, S27, S28 – High |
| Turns lock-to-lock | About 2.5 (Report A) vs about 2.7 (Report B). Geometry check: 9.86 m circle on 2.57 m wheelbase needs about 32° outer-wheel lock; 14:1 gives about 2.5 turns for ±32° | turns | Low–Medium |
| Turning circle | 9.86 (i3) / 10.31 (i3s) curb-to-curb | m | S26 – High |
| Brake system | Hydraulic with ATE master cylinder, power booster, DSC aggregate, DOT 4 LV fluid, rear-axle electromechanical parking brake (EPB). Master cylinder: BMW 34336858912, 0.531 kg, bore 23.8 mm (Bosch 0 204 800 000 aftermarket cross-reference, Medium; this supersedes the earlier value). The earlier listing was **25.4 mm** (I01-filtered listing; an unfiltered page shows 23.8 mm). Booster type, front/rear bias, ABS/DSC thresholds: not found | – | S44 (R-C) – Low; fluid Medium |
| Front brake | 280 × 20 mm internally vented (min. 18.4 mm) | mm | S21 – Medium/High |
| Rear brake | **280 × 10 mm solid** (min. 8.4 mm; BMW #34216861013). Report C’s ‘all four vented’ wording does not match the OEM part data, so the solid rear disc stands | mm | S21, S31 – Medium/High |
| Brake pads | Front 131 × 53–65 × 14 mm; rear 123 × 46–48 × 16 mm | mm | S21 – Medium/High |
| Caliper piston diameter | Single-piston floating calipers: **54.0 mm front** (BMW #34116860269) / **34.0 mm rear EPB** (BMW #34216860005) | mm | S29, S30 – Medium |
| Instrumented braking | **100–0 km/h: 35.5 m** (ADAC 2019 i3 120Ah on 155/70R19; about 1.11 g average). Car and Driver 70–0 mph: 160 ft (2014 i3 REx), 163 ft (2014 i3 BEV), 177 ft (2017 i3 BEV on all-season EP600). i3s: not found. Cold vs hot split: not found | m / ft | S37, S41 (R-C) – Medium; older cars |
| Instrumented skidpad | 0.80 g (2014 i3 REx), 0.77 g (2017 i3 BEV on EP600), DSC off, 300 ft pad. i3s: not found | g | S41 (R-C) – Medium; older cars |
| Standard wheels / tires, i3 | 5J×19 ET43 with 155/70R19 84Q on both axles (BMW 11/2018). Optional mixed 19-inch: 5J ET43 front, 5.5J×19 ET53 rear with 175/60R19 86Q. Approved winter M+S (EU type approval, S61): **155/70R19 88Q M+S XL** on **5J×19 ET28** (wide-arch i3s / `0330` winter rim) or **5J×19 ET43** (standard i3 rim; sits ~20 mm F / ~24 mm R further inward under wide `0330`/i3s arches) | in / mm | S26, S61, S22, S23 – High |
| 20-inch, i3 (option) | Front 5J×20 ET43 with 155/60R20 80Q; rear 5.5J×20 ET53 with 175/55R20 89Q XL | in / mm | S61, S22 – High |
| 20-inch, i3s & `0330 Sports Package` (Style 431) | Front 5.5J×20 ET33 with 175/55R20 89T XL; rear 6J×20 ET39 with 195/50R20 93T XL (standard on i3s and factory option `026N` + `0330` on standard `8P21` i3 120Ah) | in / mm | S26, S61, S62 – High |
| Bolt pattern / centre bore / fasteners | 5×112 mm / 66.6 mm / M14×1.25 conical-seat lug bolts, 140 Nm | – | S22, S23 – High |
| Cold pressures (120Ah placard `BMW 6895913`) | **2.5 front / 2.8 rear (36 / 41 psi)** normal load (2 persons); **2.7 front / 3.0 rear (39 / 44 psi)** full load (4 persons), across all approved 19" and 20" sizes. *(Earlier 60Ah/94Ah / S22 listed 2.3 / 2.8 normal and 2.8 / 3.2 laden)* | bar | S63 – High |
| Factory tire model | Bridgestone Ecopia EP500 (ologic). The 2017 Car and Driver BEV test car wore EP600 all-season tires | – | Medium |
| Tire EU label (R-C) | Rolling resistance B and noise 69 dB on 155/70R19, 175/60R19, 175/55R20, 195/50R20; C on 155/60R20. Wet grip B on 155/70R19, 175/55R20, 195/50R20; C on 175/60R19 and 155/60R20. UTQG 440 A A on 155/60R20 | – | S45 (R-C, label database) – Medium |
| Nominal tire diameter | 699.6 (155/70R19), 692.6 (175/60R19), 694.0 (155/60R20), 700.5 (175/55R20), 703.0 (195/50R20); unloaded | mm | Derived – High |
| Wheel weight, 20-inch Style 430 | **9.15 kg front (5J) / 9.25 kg rear (5.5J)**, Otto Fuchs forged, from the manufacturer’s site | kg | S46 (R-C) – Medium/High |
| Wheel weight, 19-inch | Three forged styles were sold, which explains the earlier conflict. One forum post quoting Fuchs codes lists Style 427: 7.20 / 7.50 kg, 428: 8.20 / 8.67 kg, 429: 8.90 / 9.15 kg (front / rear). Single source, so Low until confirmed | kg | S47 (R-C, Tier D) – Low |
| Wheel weight, i3s Style 431 | Not found. The earlier 10.92 kg figure (Report B) is unverified. Weigh one or check BMW ETK group 36 | kg | Gap |
| Tire unit weights | Catalog weights found: 7.3–9.5 kg depending on size (see Pass 5 additions) | kg | Gap |
| Tire grip / cornering stiffness / Crr / Pacejka data | Not published. Report A’s \~750 N/deg is an unsourced estimate. Use vehicle skidpad (0.77–0.80 g) as a target, and a generic tire model tuned to it | – | Gap |

### How the two extra reports (A, B) and Report C were treated

- **Adopted from earlier checks:** wheel widths and offsets, bolt pattern, 66.6 mm bore, M14×1.25 bolts, tire pressures, brake disc sizes/thickness, pad sizes.
- **Report B errors (BMW disagrees):** centre bore 72.6 mm (real 66.6), i3s power 137 kW (BMW 135), weight distribution 50/50 (BMW 48/52). *(Correction in Pass 6: Report B’s 19-inch offset `+28 mm` was **not** an error — `S61` confirms `5Jx19 ET28` is BMW’s official OEM M+S winter wheel offset for wide-arch i3s / `0330 Sports Package` cars, alongside standard `5Jx19 ET43`.)*
- **Report A errors (BMW disagrees):** steering ratio 15.0:1 / 14.2:1 (BMW 14:1), 0–60 mph 6.8 / 6.3 s (BMW 7.2 / 6.8), weight distribution 45/55 (BMW 48/52), i3s track widening, ground clearance. Its spring rates and motion ratios therefore rest on shaky inputs.
- **Report C errors or weak spots:** i3s corner speed at 4775 rpm (BMW chart says 7000), ‘all four discs vented’ (rear is solid), i3s rear track left unresolved even though BMW’s sheet lists it, regulatory brake-light band presented as an i3 value, and several figures taken from 2014–2017 cars. Its spring windows are calculated from aftermarket dimensions, not published rates.

## 5. Interior and instruments

BMW's 2020 brochure (S27) lists four interior designs, all with a leather steering wheel and a column-mounted drive selector:

- **Atelier (base):** dark trim with grey 'Neutronic' cloth (Aragats Grey) and BMW i Blue stitching and bolster accents; kenaf-fibre trim in dash and doors, Andesite Silver matt trim finisher, black instrument panel.
- **Loft:** 'Electronic' cloth/Sensatec combination in Carum Spice Grey with brown accent, light grey dash and side panel sections, Electronic Brown trim finishers.
- **Lodge:** climate-regulating wool cloth with 'Solaric' Brown leather, instrument panel in Carum Spice Grey soft nappa leather, dark oak matt trim (eucalyptus matt optional), Satin Silver steering wheel accent.
- **Suite:** Vernasca leather in Dark Truffle on seats and instrument panel, dark oak matt wood trim, Satin Silver steering wheel accent.

Materials per BMW: kenaf fibre, almost 100% recycled polyester cloth, FSC-certified eucalyptus and oak. Other equipment: electric glass roof with integrated wind deflector, optional BMW i Blue seat belts, Harman Kardon system (360 W, twelve speakers), Navigation Professional with iDrive Touch Controller, foldable front armrest.

**Instrument cluster (updated):** BMW's NZ 120Ah specification sheet lists a **5.7 in free-standing colour TFT** (S38, via Report C, corroborated by CarExpert for the 2019 i3s). The '5.5 in' figure comes from salvage-yard interchange listings, not BMW. Central display: 6.5 in (Business) or 10.3 in (Professional). Part numbers seen on dismantler listings: 62105A08591 / 5A08590 / 8729431. **Still not found:** pixel resolution (800×480 is unverified), fonts, colours, warning-light layout and power-meter layout. Get those from photos of a real dash (section 8). BMW's YouTube walkthroughs are all-rights-reserved, so use them for reference only.

## 6. Exterior details

**Paint (BMW 2020 brochure, S27 – High):** six colors, two non-metallic and four metallic. Capparis White B85, Fluid Black C2W and Mineral Grey C2V come with BMW i Blue highlights; Melbourne Red C32, Imperial Blue C1W and Blue Ridge Mountain C4Z come with Frozen Grey metallic highlights. The highlights sit on the side skirts and the double-kidney grille. A black belt runs from the bonnet across the roof to the rear, giving the two-tone look. Earlier years offered other colors (Report A lists Protonic Blue C01); check the brochure for your model year.

**Wheels (S27):** 19-inch Star-spoke 427 (EfficientDynamics), turbine 428 and 429 with mixed tires; 20-inch double-spoke 430 and 431 (431 also in Jet Black, and on the i3s); some designs are closed for aerodynamics, four are i3-only. **Sport package:** 20-inch wheels, 10 mm lowering, wide wheel-arch trims, gloss black aero-flap sills.

**Lights (updated, R-C, Medium, from OEM parts listings):**

| Item | Pre-LCI (2014–2017) | LCI (2018–2022) |
| --- | --- | --- |
| Headlights | Base: halogen H7 low and high with LED U-shaped DRL. Option: LED low beam with halogen high beam | Full LED standard (low and high); adaptive LED optional |
| Front bumper | Round fog/parking lamps | Horizontal LED turn indicator; LED fog/DRL |
| Rear | LED tail lamps | Glass-integrated LED tailgate lamps (part shared 2014–2021) |
| Mirrors | LED indicators in mirrors across I01 and LCI | same |

The exact rear bumper vs tailgate split of brake, fog and reverse elements (EU vs US) is **not found**; check the owner's manual lighting table or ISTA wiring diagrams. Charge port is on the right rear (S8). Mirror, wiper, badge and grille details and the charge-port animation were not sourced; take them from photos. **Underbody:** flat aluminium Drive module with the battery in the middle and the motor and transmission at the rear (S27 – High).

## 7. Sound

| Item | Finding | Source/Confidence |
| --- | --- | --- |
| AVAS, EU/Australia | Active **0–20 km/h** forward and in reverse, fading out above 20 km/h (UN R138 / EU 540/2014; mandatory on new EU type approvals from July 2019). Required minimum about 50 dB(A) at 10 km/h and 56 dB(A) at 20 km/h (measured at 2 m), maximum 75 dB(A), pitch shift of at least about 0.8–1% per km/h | S48 (R-C, BMW Australia FAQ) – High |
| AVAS, US/Canada | FMVSS 141: from standstill (in D or R) up to **30 km/h** (18.6 mph); all new EVs from Sept 2020 | S17, S49 – Medium |
| AVAS observations | Forum users report the sound fading around 20 mph (about 32 km/h), which matches the US-spec band. Original BMW 'Audible Pedestrian Protection' rose in pitch with speed and had a defeat button | S17, S34 – Medium |
| Description | A BMW spokesperson likened the standard i3 sound to a sci-fi starship turbine | S17 – Medium |
| Noise levels | 68 dB type-approval pass-by (i3s 120Ah); 68.7 dB(A) interior at 130 km/h (i3 120Ah) | S37 (R-C, ADAC) – Medium |
| Motor whine pitch vs speed | **No measured spectrogram found.** Derived: electrical fundamental f = 0.1 × motor rpm Hz (6 pole pairs). A forum note mentions motor hum at 30–50 km/h (Low) | Derived – Medium; measured Gap |
| Door/indicator/chime/charge sounds | Not sourced; record or sample from real-car videos and check licences | Gap |

Sound-design tip: derive motor pitch from rpm (rpm ≈ speed × 9.665 ÷ tire circumference), layer a high-frequency whine plus an AVAS loop that fades out near 20 km/h (EU config) or 30 km/h (US config). Search for 'BMW i3 120Ah onboard acceleration', 'BMW i3 interior sound' and 'BMW i3 AVAS' and check the licence before sampling.

## 8. Reference material for modeling

- **BMW PressClub** (press.bmwgroup.com): model-year product guides, media-information sheets and press photos. Highest reliability.
- **BMW Technical Information System** (bmwtechinfo.bmwgroup.com): service bulletins with tech data. Full workshop manuals need paid access.
- **BMW technical training PDFs** (named in Report C, not fetched): ST1402 / '04\_I01-Chassis-and-Suspension', ST1851 (120Ah high-voltage battery), '05\_I01-General-Vehicle-Electronics', '06\_I01-High-voltage-Components', 'I01-I01s\_LCI'. These are the best public-ish route to bushings, battery limits, 12 V and REx logic.
- **RealOEM / ETK** (realoem.com, Leebmann24, PartsLink24): part numbers for springs (group 31/33), stabilisers, wheels (group 36).
- **Owner's manual:** download the PDF for your model year from BMW's owner portal.
- **Blueprints / teardowns:** search 'BMW i3 battery pack teardown', 'BMW i3 carbon fiber production', 'BMW i3 underbody'. Verify image licensing before texturing from photos.

## 9. BeamNG-specific guidance

**Official docs:** BeamNG's documentation covers the electric-motor shift logic controller: it handles shifting and regen for electric drivetrains, lists `motorNames` and regen factors, and notes electric motors support PRND only (S15). The docs say they are incomplete, so confirm property names in-game.

**Schematic snippets (verify key names against current vanilla EV jbeam files):**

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
  "torque": [["rpm","torque"],[0,250],[4775,250],[6000,199],[8000,149],[10000,119],[11400,105]],
  "maxRPM": 11400
}
```

For the **i3s** use the i3s column of the torque table above (270 Nm to 4500 rpm, rising to 135 kW at 7000 rpm) and set `maxRPM` to about 12,000 (a placeholder: the minimum for 160 km/h is about 11,670 rpm), with the 160 km/h limiter in the controller. A hard 11,400 rpm limit would cap the i3s near 156 km/h. BeamNG torque values are theoretical torque before friction; subtract friction and dynamic friction to get net torque (S16). Copy battery capacity, regen power limit and energy-storage linking from a vanilla EV jbeam and edit them.

**Regen controller targets (placeholders from the sources above):** creep torque 0; one-pedal braking down to 0 km/h; 50 kW max regen power; lift-off decel about 0.75 m/s² at 100 km/h rising to about 1.25–1.75 m/s² below 60 km/h; brake lights on above an assumed value inside the 0.7–1.3 m/s² band. Community notes (S16): the vanilla regen curve keeps rising with speed; a community 'Updated Shiftlogic Automatic Transmissions' mod adds a constant-torque-then-constant-power regen curve and brake blending. Check its permission terms before reuse.

**CFRP body in jbeam (Low, modeling advice):** high-stiffness cabin beam set with a high deform threshold relative to break strength so it cracks instead of bending; aluminium Drive module as the progressively-deforming zone; thermoplastic panels as flexbodies with moderate stiffness and breakable mounts; breakGroups for door skins and glass.

**Base vehicles/tools:** open the vanilla vehicle zips and search for `electricMotor` to find EV configs. Workflow: Blender → DAE/Collada via the BeamNG exporter, PBR materials, separate collision/LOD meshes; check the official modding docs for texture size and LOD conventions.

## 10. Gaps and uncertainties

- **Resolved in Pass 4, 5 and 6:** cluster size (5.7 in); 94Ah gross energy (33.2 kWh); pack mass (274 kg); i3 max rpm (about 11,400, peer-reviewed papers); i3s peak power at 7,000 rpm and 75 kW nominal at 4,800 rpm (BMW German catalog & S61 type-approval); brake master cylinder (BMW 34336858912, 23.8 mm bore); unmounted EP500 tire weights; wheel and tire pairing by style; no creep in D; the accelerator pedal has deceleration, coasting and acceleration zones; ADAC braking and roll-on figures; AVAS bands; motor-code `IB1P25B` (S61); 20-inch Style 430 wheel weights; the 22 mm ARB lead was a Kia/Hyundai bushing; DSC is not fully switchable in normal driving; **120Ah cold tire pressures `2.5/2.8` normal and `2.7/3.0 bar` full load (S63 `BMW 6895913`)**; **19-inch `5Jx19 ET28` OEM M+S winter offset & `88Q XL` rating (S61)**; **12 V 20 Ah AGM auxiliary battery (`A020`, S62)**; **`0330 Sports Package` + `026N` 20" Style 431 on standard `8P21` i3 120Ah (S61, S62)**.
- **Still not verified (not on the open web; RealOEM, ISTA and the BMW training PDF bodies stayed blocked):** spring rates and geometry, damper data, bump-stop rates, motion ratios, ARB diameters (front and rear) and whether a rear bar exists, caster and toe, front camber spec, ABS/DSC thresholds, brake bias, booster part number, per-corner weights, CG height, roll centres, torsional stiffness, tire grip and rolling resistance, weights of wheel Styles 427–429 (single source) and 431, brake-blend and brake-light calibration, battery power limits, REx auto-start SOC, torque curve above the peak and the i3s rpm limit, i3s instrumented test data, cluster resolution and fonts, measured sound data.
- **Conflicts that remain:** i3s rear track (1578 vs 1570 mm); i3 peak-power speed 4775 vs 4800 rpm; i3s corner speed (BMW chart 4500 / 7000 vs the 4775 arithmetic); motor OE part number 12358629034 vs 12 35 5 A07 A83; ARB diameters; alignment values (Report A vs B); 19-inch wheel weights (single source); roller-mode behaviour (owner report only).
- **How to close the rest:** (1) collect part numbers by hand from RealOEM for springs, ARBs, dampers, wheels and booster, then one lookup pass on LLLParts and Leebmann24; (2) measure spring wire, outer diameter, free length and coil count and the front ARB diameter on the real car; (3) OCR the BMW training PDF 04\_I01 pp. 6–59 and the owner’s manual body locally; (4) log OBD data for the torque curve, rpm limit and lift-off deceleration; (5) calibrate against 0–100 km/h 7.3 / 6.9 s, 100–0 km/h 35.5 m and skidpad about 0.78 g.

## 11. Values to use (merged, tagged by quality)

**Official (BMW / Type-Approval):** all dimensions, masses and 48/52 and 47/53 axle splits (S26, S61); i3 rear track 1576 mm; i3s / `0330 Sports Package` 10 mm lowering; power and torque anchors; i3s peak at 7000 rpm and 75 kW continuous at 4800 rpm (`P2/A26`, S61); `IB1P25B` motor code (S61); 9.665:1 ratio; 14:1 steering; tires, wheel sizes and offsets including `5Jx19 ET28` & `ET43` (`155/70R19 88Q M+S XL`) and `Style 431` `ET33/ET39` on `8P21` `0330` (S61, S62); 120Ah cold pressures `2.5/2.8 bar` normal and `2.7/3.0 bar` full load (`BMW 6895913`, S63); 12 V 20 Ah AGM battery (`A020`, S62); rear disc 280 × 10 mm solid; front and rear caliper pistons; 50 kW regen; 5.7 in cluster; EU AVAS 0–20 km/h; BMW part numbers for the master cylinder (34336858912) and front stabiliser (31 35 6 799 091).

**Derived or measured by third parties (use, but note the source):** max rpm about 11,400 (i3) and at least 11,670 (i3s); 20-inch wheel mass 9.15 / 9.25 kg (Style 430); EP500 unmounted tire weights 7.3–9.5 kg; master cylinder bore 23.8 mm; pack mass 274 kg; motor efficiency above 94 % from 2,500 to 9,000 rpm; no creep in D; coasting zone on the pedal; ADAC 100–0 35.5 m; skidpad targets 0.77–0.80 g; loaded axle weights about 680 / 740 kg (i3s, aggregator); motor electrical frequency 0.1 × rpm Hz.

**Placeholders (estimate; replace when measured):** springs front about 24 and rear about 30 N/mm (i3s +10–15 %); ARB 27/16 mm (i3) and 28/18 mm (i3s); alignment values in section 4; dampers at 0.3–0.4 critical; regen decel curve; brake-light threshold inside the 0.7–1.3 m/s² band; i3s `maxRPM` of about 12,000; i3s torque shape between 4500 and 7000 rpm; 19-inch wheel weights 7.2–9.2 kg by style; Style 431 wheel weight.

## Prioritized checklist (what you still need to gather)

1. Collect part numbers by hand from RealOEM (springs, dampers, ARBs, bump stops, booster, wheels) and run one lookup pass on LLLParts and Leebmann24.
2. Measure on the real car: front ARB diameter, spring wire diameter, outer diameter, free length and coil count, wheel and tire weights (wheel style from the marking on the back).
3. Four-corner weights and wheel-arch heights.
4. Open BMW Media Information 11/2018 in a desktop browser and trace the torque/power charts for both cars.
5. OBD log: torque against rpm up to the limiter, lift-off deceleration, brake-light trigger.
6. OCR the BMW training PDF 04\_I01 (pp. 6–59) and the owner's manual body (REx SOC, brake lights, roller mode).
7. Photos and recordings: cluster, motor whine, AVAS, doors, indicator, chimes, charge port.
8. Validate the model: 0–100 km/h (7.3 / 6.9 s), 80–120 km/h (5.1 / 4.3 s), 100–0 km/h (35.5 m), skidpad (about 0.78 g).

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
- S17: InsideEVs / dpa AVAS articles, Siemens AVAS white paper, t3n/EnBW
- S18: carexpert.com.au spec pages
- S19: Autocar, Detroit Bureau REx articles
- S20: bmwblog.com LifeDrive coverage
- S21: Brembo parts catalogue, BMW i3 (I01) – bremboparts.com/europe/en/catalogue/bmw-i3-i01-electric/000024378-1
- S22: koleso.ee BMW i3 I01 wheel and tire data – koleso.ee/en/valuveljed/bmw/i3/254/i01-2017-2022/527
- S23: wheel-dealer fitment pages (alloywheelsdirect.net, vehicles.threepiece.us)
- S24 / S25: two user-supplied research reports (A and B), unsourced; used only where cross-checked
- S26: BMW Media Information 11/2018, technical specifications i3 / i3s 120Ah – press.bmwgroup.com/global/article/attachment/T0284828EN/421721/
- S27: BMW i3 / i3s brochure, Nordic market 2020 – bmw.dk/content/dam/bmw/marketNORDICS/common/Downloads/Kataloger/BMW\_katalog\_I01.pdf
- S28: Green Car Reports, 2018 BMW i3s first drive (7 Mar 2018)
- S29: Skruvat.no – front brake caliper, BMW #34116860269
- S30: Mekster.no – rear EPB caliper, BMW #34216860005
- S31: UroTuning.com – rear rotor, BMW #34216861013
- S32: Euro NCAP 2013 BMW i3 results (4 stars)
- S33: BMWBLOG (Mar 2020) – difference between i3 and i3s (ARB, lowering)
- S34: mybmwi3.com forum – AVAS fade-out around 20 mph
- S35: Reddit r/BMWi3 (2014) – regen and brake-light discussion

Added 18 Dec 2026 (Pass 4, all via Report C; **not opened by me**, quoted at the report's stated tier):

- S36: Report C itself (second deep-research report, 2026)
- S37: ADAC Autotest / catalog pages for i3 120Ah and i3s – adac.de/rund-ums-fahrzeug/autokatalog/marken-modelle/bmw/bmw-i3/
- S38: BMW NZ 120Ah specification sheet (5.7 in cluster) – media.adtorqueedge.com/new-cars/bmw-nz/specs/bmw-i3-specifications.pdf; BMW Media Information 09/2018 copy on Scribd (document 554589244)
- S39: Max motor speed in academic literature – mdpi.com/1996-1073/16/4/1657 and mdpi.com/1996-1073/18/21/5802
- S40: BMW 03/2018 i3s catalog wording on sport suspension (front stabiliser, 10 mm lowering), via Report C
- S41: Car and Driver instrumented tests of 2014 and 2017 i3 – caranddriver.com/reviews/a15078999/2017-bmw-i3-ev-test-review/ and a15107614
- S42: Autodoc coil-spring catalog for BMW i3 I01 (Eibach, Sachs, KYB, Monroe, RIDEX) and Febi bump-stop listings – autodoc.parts/car-parts/coil-springs-10213/bmw/i3/i3-i01C
- S43: Alvadi and Trodo damper listings (Bilstein B4, Sachs, Boge cross-references)
- S44: Autodoc master-cylinder listing for BMW i3 I01; RealOEM group 34 (EPB)
- S45: Tire Reviews EU-label database for Bridgestone Ecopia EP500 and Bridgestone EMEA press release
- S46: Fuchsfelge – Otto Fuchs Style 430 forged wheel page (fuchsfelge.com/en/diversity/wheel-overview/detail/bmw-i3-exclusive-forged-wheel-333.html)
- S47: GoingElectric forum thread quoting Fuchs wheel weights (goingelectric.de/forum/viewtopic.php?t=86525)
- S48: BMW Australia AVAS FAQ (bmw.com.au)
- S49: HELLA / Siemens AVAS summaries (nordicevhub.com)
- S50: TU Eindhoven EVS28 one-pedal-driving paper (researchgate.net/publication/323522409)

Added 18 Dec 2026 (Pass 5, via Report D; **not opened by me**, quoted at the report’s stated tier):

- S51: Report D itself (fourth research report, 2026); ADAC and Motor Trend pages on the i3s 120Ah (no instrumented i3s test)
- S52: BMW German catalog 10/2018 – autocatalogarchive.com/wp-content/uploads/2018/10/BMW-i3-i3s-2018-GER-.pdf (pp. 8, 9, 10, 26–27, 39)
- S53: BMW UK brochure 05/2020 – autocatalogarchive.com/wp-content/uploads/2020/05/BMW-i3-i3s-2020-UK.pdf
- S54: BMW Technical Training ST1403a, 04\_I01 Chassis and Suspension (table of contents and pp. 78–85 readable) and 11\_I01 Displays and Controls – archive.org item BMWTechnicalTrainingDocuments
- S55: BMW Technical Training ST1851, I01 High-Voltage Battery 120 Ah (Scribd preview, pp. 1–10)
- S56: BMW Media Information 09/2018, spec table, via Scribd document 554589244
- S57: US DOE / ORNL FY16 EDT Annual Report (pp. 197–210); TU Graz / MDPI Energies 18-05928; Herrera, University at Buffalo (2020)
- S58: LLLParts 34336858912; Leebmann24 pages 10140597 and 10164646; K Motorshop Bosch 0204800000 (kmotorshop.com/en/article-detail/view/262834); Mister-Auto and Summit Racing Delphi TD994W pages
- S59: TireSize.com Ecopia EP500 table; CARiD; Megahjul; Tires-Easy
- S60: BMW 2021 German owner’s manual quick guide (firstev.de); EV-Database 120Ah and Elbilradar; BMW i3 Quick Start Guide 2016 (Scribd)

Added 20 Dec 2026 (Pass 6, primary EU OEM / type-approval documentation, Tier A – High):

- S61: EU type-approval registration document for 2021 BMW i3 120Ah (`BMWi-1/8P21/0AW4000S`: `P5 = IB1P25B`, `P2/A26 = 75 kW`, `G = 1270 kg`, `F1 = 1710 kg`, `N = 770 / 965 kg`, `T = 150 km/h`, approved wheel/tire combinations including `5Jx19 ET28` / `ET43` M+S and `Style 431` `ET33/ET39`)
- S62: BMW factory build-option specification for 2021 I01 `8P21` (`0330 Sports Package`, `026N` 20" Style 431, `04T9` heat pump, `0494` seat heating, `04U9` AVAS, `02VB` TPMS, `A020` 20 Ah AGM 12 V battery, `08R9` R1234yf)
- S63: BMW OEM door-jamb tire-pressure placard (`BMW 6895913`, 120Ah LCI: `2.5 / 2.8 bar` normal, `2.7 / 3.0 bar` full load across all approved 19" and 20" sizes)

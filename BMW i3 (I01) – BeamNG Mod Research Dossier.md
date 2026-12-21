# BMW i3 (I01): BeamNG mod research dossier

Data as of 21 Dec 2026. Default target: 2019–2022 i3 120Ah (`8P21`) and i3s 120Ah.

**Confidence:** High = official BMW / type approval. Medium = reputable third party. Low = estimate, derived or single source. `[S#]` = source (end of file). `R-C` = quoted from a second-hand research report, not opened directly (as are S36–S60).

**Precedence:** BMW / type-approval data beats everything. Parts-shop weights [S64] are often boxed or shipping weights.

## 1. Targets and readiness

**Calibrate against:** 0–100 km/h 7.3 / 6.9 s (i3 / i3s), 80–120 km/h 5.1 / 4.3 s, 100–0 km/h 35.5 m, skidpad about 0.78 g, axle split 48/52 and 47/53, ride frequency about 1.3 Hz front and 1.5 Hz rear.

| Area | Ready | Still missing | Effect if wrong |
| --- | --- | --- | --- |
| Body, dimensions, mass | ~95 % | i3s rear track (1570 or 1578 mm; use 1578) | Negligible |
| Powertrain | ~80 % | i3s torque 4500–7000 rpm, i3s rpm limit, roll-off above peak | Acceleration above ~100 km/h |
| Brakes | ~75 % | Bias, ABS/DSC thresholds, blending | Lock-up order, stability |
| Wheels, tires | ~70 % | Grip, cornering stiffness, Crr, several wheel weights | Understeer limit |
| Suspension | ~40 % | Spring rates, ARB diameters, damper curves, alignment, motion ratios, CG height, corner weights | **Largest risk.** ARB stiffness scales with diameter⁴; ±20 % spring rate is noticeable but tunable |
| Regen, electrical | ~60 % | Decel curve, brake-light threshold, blending, battery limits, REx trigger | Lift-off feel |
| Interior, cluster, sound | ~40 % | Cluster resolution and fonts, measured sound | Immersion only |

**Spring rate by measurement:** k = G·d⁴ / (8·D³·Na), G = 80,000 N/mm², d = wire diameter, D = mean coil diameter (OD − d), Na = active coils.

## 2. Variants

| Variant | Years | Battery gross / net | Output | Notes | Model? |
| --- | --- | --- | --- | --- | --- |
| i3 60Ah (+REx) | 2013–2016 | ~22 / 18.8 kWh | 125 kW / 250 Nm | DIN 1195 kg (BEV) | Optional |
| i3 94Ah (+REx) | 2016–2018 | 33.2 / 27.2 kWh (33.77 unsupported) | 125 / 250 | DIN ~1245 kg; REx 1365 kg | Optional |
| i3s 94Ah (+REx) | late 2017–2018 | 33.2 kWh | 135 / 270 | Wider track and fenders, sport suspension | Optional |
| **i3 120Ah** | 2019–2022 | 42.2 / 37.9 kWh | 125 / 250 | Also factory-available with `0330 Sports Package` (i3s suspension, flares, 20" Style 431; 150 km/h) [S61, S62] | **Base + sport-package config** |
| **i3s 120Ah** | 2019–2022 | 42.2 / 37.9 kWh | 135 / 270 | Wide body, sport suspension, staggered 20" | **Sport config** |
| i3 / i3s 120Ah REx | 2019–2021/22 | same | + 28 kW generator | About +140 kg (US); Cd ~0.30. Dropped in EU for 120Ah, sold in US (8P43/8P83) through 2021 | **Config** |

Regional versions are not catalogued (only a Japan facelift sheet [S7]). Production ended July 2022 (ArenaEV). Suggested build: one 2019+ facelift body with i3, i3s and REx configs; earlier batteries change only mass, capacity and range.

## 3. Summary and dimensions

| Parameter | i3 120Ah | i3s 120Ah | Source |
| --- | --- | --- | --- |
| Length / width / height (mm) | 4011 / 1775 / 1598 | 4006 / 1791 / 1590 | S26 High |
| Width with mirrors (mm) | 2039 | not found | S8, S9 Medium |
| Wheelbase (mm) | 2570 | 2570 | S26 High |
| Track front / rear (mm) | 1571 / 1576 | 1592 / 1578 (rear: see below) | S26 High; i3s rear Medium |
| Overhang front / rear (mm) | 715 / 726 | 714 / 722 | S26 High |
| Ground clearance (mm) | 139 | 131 (sport suspension −10 mm) | S26, S27, S40 High |
| Weight EU (with 75 kg driver) / DIN (kg) | 1345 / 1270 | 1365 / 1290 | S26 High |
| Max weight / payload (kg) | 1710 / 440 | 1730 / 440 | S26 High |
| Max axle load front / rear (kg) | 770 / 965 | 770 / 980 | S26 High |
| Unladen axle split (%) | 48 / 52 | 47 / 53 | S26 High |
| Cd × frontal area (m²) | 0.29 × 2.38 | 0.30 × 2.41 | S26 High |
| Turning circle (m) | 9.86 (ADAC ~10.0) | 10.31 (ADAC ~10.3) | S26 High |
| Luggage (L) / doors / seats | 260–1100 / 5 / 4 | same | S26 High |

Loaded i3s: 1420 kg total, 680 front / 740 rear (derived) [S60, Low–Medium].

**i3s rear track:** 1578 is from S26, but R-C could not confirm it (1578 also appears as the pre-LCI height). The 10/2018 German catalog shows 1570 (i3: 1577) [S52]; a 11/2017 drawing has an unlabelled "1570 1592 1586 1791"; Wikipedia cites 1592 / 1578; the UK brochure says only "+40 mm". Check the i3s column of S26.

**Construction:** CFRP passenger cell (Life module); aluminium Drive module with battery, motor, suspension and crash structure; injection-moulded thermoplastic skin; bolted and bonded; magnesium instrument-panel carrier; no B-pillar; rear-hinged rear doors [S6, S20]. No I01 torsional stiffness found. Do not use 50,000 Nm/° (BMW i8) or 38,200 Nm/° (Audi A8).

**Crash behaviour:** Euro NCAP 2013, 4 stars (adult 86 %, child 81 %, pedestrian 57 %, safety assist 55 %); weak points were bonnet edge / A-pillar for pedestrians, rear belt reminder and side-pole chest protection; side barrier scored maximum [S32]. Modelling inference: aluminium rails crumple progressively; CFRP cell very stiff, cracks or delaminates rather than bends; skin flexes, then pops off; battery floor is the stiffest, lowest mass.

## 4. Powertrain

| Parameter | Value (i3 / i3s) | Source |
| --- | --- | --- |
| Motor | Rear-mounted hybrid synchronous PM, 6 pole pairs (12 poles), integrated power electronics, charger, regen | S26 High; S57 |
| Motor code | **IB1P25B** (`P5`); IB1P23M0 appears to be the same unit. BMW OE 12358629034 (also 12377626081 / -083) vs 12 35 5 A07 A83: unresolved | S61 High; R-C |
| Peak power / torque | 125 kW / 250 Nm; 135 kW / 270 Nm | S26, S27 High |
| Peak-power speed | 4775 (diagram) or 4800 (table); i3s 7000 rpm | S26, S27, S52 High |
| Torque plateau | 0–4775; i3s 0–4500 rpm | S26 High |
| Continuous rating | 75 kW at 4800 rpm, both (ECE R85 30-min, `P2/A26`) | S26, S61 High |
| Max rpm i3 | ~11,400 (academic sources; no BMW figure). 150 km/h needs ~11,000 | S39, S57 Medium/High |
| Max rpm i3s | Not published. 160 km/h needs ≥11,670 (~11,900–12,000 loaded radius); 11,400 would cap near 156 km/h | Derived |
| Gear ratio | 9.665:1, two-stage helical | S26 High |
| Top speed (limited) | 150 / 160 km/h | S26 High |
| 0–60 / 0–100 km/h | 3.8 / 7.3 s; 3.7 / 6.9 s | S26 High |
| 0–60 mph | 7.2 / 6.8 s (REx i3s 7.6 in one test) | S1, S28 |
| 60–100 / 80–120 km/h | 3.8 s (ADAC i3) / 5.1 s; i3s 80–120 4.3 s | S37, S26 |
| Power to weight (DIN) | 10.2 / 9.6 kg/kW | S26 High |
| DC link / max phase current | 250–400 V / 400 A; ~530 A DC locked-rotor at 250 Nm; torque linear in current | S57 |
| Back-EMF | 275 V peak at 11,400 rpm (2016 car) | S57 |
| Efficiency | Motor >94 % at ~2500–9000 rpm above ~125 Nm; inverter 88–99 %; combined >90 % | S57 |
| Electrical frequency | f (Hz) = 0.1 × rpm | Derived |
| Eco Pro | Pedal detent ~56 mph, can be pushed through; adjustable 50–80 mph | S28 |

No i3s instrumented test found (ADAC, Motor Trend) [S51].

### Torque curve

| rpm | 0 | 4500 | 4775 | 5000 | 6000 | 7000 | 8000 | 10000 | 11400 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| i3 (Nm) | 250 | 250 | 250 | ~239 | ~199 | ~170 | ~149 | ~119 | ~105 |
| i3s (Nm) | 270 | 270 | ~257 | ~246 | ~210 | 184 | ~161 | n/e | n/e |

High: i3 to 4775, i3s to 4500 and at 7000. The rest is Low (interpolation / constant power). i3: 125 kW constant above 4775. i3s: 127 kW at 4500, rising linearly to 135 kW at 7000. R-C puts the i3s corner at 4775 (270 Nm × 500 rad/s = 135 kW), but BMW's chart puts peak power at 7000, so that is kept. Trace the S26 chart to settle it.

### Regen and pedal

| Item | Finding | Source |
| --- | --- | --- |
| Max regen | 50 kW | S26 High |
| Creep in D | **None** | ADAC, EVS28 (R-C) |
| Low speed | Brakes to a standstill, no fade-out | ADAC (R-C) |
| Lift-off decel | ~0.75 m/s² at 100 km/h; 1.25–1.75 below 60 (early test car) | S50 Low/Medium |
| Pedal zones | Deceleration, coasting, acceleration / constant. Early car: no coasting below ~6 km/h | S60, S50 |
| Brake lights | R13-H: required above 1.3 m/s², optional 0.7–1.3, prohibited below 0.7. BMW's own threshold unknown | R-C |
| Blending | Not documented; make tunable | Gap |

### REx

647 cc inline twin, 4 valves/cyl, BMW Motorrad derived, code W20K06A / W20K06U0 (not the motor code some dismantlers use); bore × stroke 79 × 66 mm; 28 kW at 5000 rpm; 56 Nm at 4500; 10.6:1; 9 L tank (filler right front fender, vented before refuelling); generator only, beside the motor over the rear axle [S3, S7, S19].

Hold State of Charge only below 75 % SOC (2016 UK guide); US 2019 cars reportedly need coding (forum, Low). Auto-start SOC not found (one blog ~6.5 %, Low). Charge-sustaining adds ~0.9 s to 0–60 mph (94Ah-era) [S41].

## 5. Battery, charging, electrical

| Parameter | Value | Source |
| --- | --- | --- |
| Energy gross / net | 42.2 / 37.9 kWh (94Ah: 33.2 / 27.2) | S26 High |
| Voltage / capacity | 352 V / 120 Ah | S26 High |
| Cells | 96 prismatic, 96s1p, 8 modules × 12; Samsung SDI NCM622 | S1, S10, S11 |
| Pack mass | **274 kg** (ADAC) vs 278 (batterydesign.net) vs 290 (reseller); 94Ah 256 kg | Medium |
| Pack location / size | Underfloor in Drive module; ~1660 × 964 × 174 mm; 94Ah trough reused, new modules; SOP 11/2018 | S27, S55 |
| DC charge | 50 kW max (49 peak, ~46–47 avg 10–80 % in ~36 min; sharp taper >80 %) | S26, S60 |
| AC charge | EU 11 kW 3-phase; US 7.4 kW optional, 1.2 kW single-phase standard | S26, S55 |
| 0–80 % times | DC ~45 min; 11 kW ~3.1 h; 3.7 kW ~9.4 h; 2.4 kW ~15 h | S26 High |
| 0–100 % at 11 kW | 192 min (ADAC); 4 h 15 measured (EV database) | S60 |
| Range | EPA 153 mi; NEDC 359 / 330–345 km; WLTP 285–310 / 270–285; practical up to 260 | S1, S26 (provisional) |
| Consumption | 13.1 / 14.0–14.6 kWh/100 km; derived 146–168 Wh/km real-world | S26; Low |
| Discharge limit | ~motor peak plus auxiliaries; no derating curve found | Low |
| Thermal | Active cooling standard; battery heating only with seat heating (`0494`); best ~20 °C; heat pump optional (`04T9`, R1234yf `08R9`) | S27, S62 High |
| 12 V | 20 Ah AGM (`A020`) | S62 High |

## 6. Chassis

**Your car:** S62 lists `0330 Sports Package`, `026N` wheels and `04T9` heat pump. If that build sheet is your car, use the **sport** dampers and do not assume the "standard" front springs (31336867117/-118 are listed as without S model / heat pump). Sport spring part numbers (`P330A`) are still unknown.

### Layout and settings

| Item | Value | Source |
| --- | --- | --- |
| Front | Aluminium single-joint MacPherson strut, anti-dive, coil springs, ARB | S26 High |
| Rear | Aluminium five-link (toe, camber, trailing links) on Drive module, separate coil springs | S26 High |
| Sport suspension | 10 mm lower, firmer springs and dampers, stiffer front ARB, own steering torque map, arch trims | S27, S40 High |
| Steering | EPS (Nexteer rack), 14:1, ~2.5–2.7 turns (2.5 fits the turning circle); Sport heavier. 12 V window 9–16 V; angle calibration thresholds <18 and <60 km/h (pre-LCI) | S26, S28, S54 |
| DSC | Integrated unit; wheel speed, steering angle, yaw; not fully switchable in normal driving. Roller mode: DSC and ABS off (owner report, Low) | S54 |
| Camber adjustment | Rear: eccentric bolt. Front: not adjustable without a different swivel bearing (±30′ correction parts exist) | R-C, S64 |
| Factory alignment | **Not found.** Conflicting reports: caster +5.5° vs ~+7°; toe +0.18° vs ~0; rear camber −1.67°. Forum (excluded): front camber −0°20′ / −0°30′, rear −1.6 to −1.75° | Gap |

### Springs

No OE rates found. BMW selects springs by VIN from option weights.

| Spring | Wire (mm) | OD (mm) | Free length (mm) | Coils | Mass (kg) |
| --- | --- | --- | --- | --- | --- |
| Front std, 31336867117 / -118 equivalents (SUPLEX 06498, SPIDAN 87286, KYB RA1403, Monroe SP4596) | 10.5 (Apec ACS2469: 11) | 116–117 | 319–323 (Apec 320) | 5.7 (SP4596) | 1.24–1.443 |
| Front, SUPLEX 06617 / Monroe SP4631 (trim unconfirmed) | 10.5 (SP4631) | 119 / 74 / 98 (SP4631) | 309 / 312 | 5.7 | 1.30 / 1.443 |
| Front, earlier set (Eibach R23220, Sachs 993 624, KYB, SP4631) | 10.5 | 116–117 | 306–323 | 5.7 | |
| Front heavy (Eibach R23219) | 10.8 | | 313 | | |
| Rear, earlier set (Eibach R23221–R23224) | 10.0–11.0 | ~105 | 304–354 | 6.5–7.5 | |
| Rear SUPLEX 06499 | | 107 | 343 | | 1.40 |
| Rear SUPLEX 06500 / SPIDAN 87288 | 10.8 | 105 | 331 | | 1.50 |
| Rear SUPLEX 06618 / SACHS 992 516 | | | 320 | | 1.30 |
| Rear KYB RA5363 | 10.0 | 103 | 354 | | 1.29 |
| Rear KYB RA5794 | 10.2 | 108 | 323 | | 1.40 |
| Rear KYB RA5795 | 10.2 | 105 | 323 | | 1.30 |

- **Derived rate windows (Low):** front 21–27 N/mm, rear 20–39 N/mm (60Ah up to REx/sport; OD and active coils partly assumed). The Apec 11 mm wire would sit above the front window.
- **jbeam placeholder:** front ~24, rear ~30 N/mm at the spring; i3s +10–15 %. Older estimate: ~21 / ~39.
- **Check this:** with the estimated motion ratios and unsprung masses below, 24 / 30 gives about 1.43 / 1.36 Hz (i3, DIN mass), so front higher than rear. The 1.3 / 1.5 Hz target needs about **20 / 37 N/mm**. Test both.
- Aftermarket lowering (not OE): Eibach Pro-Kit E10-20-039-01-22 (10–20 mm; front d 11.2, L 255); rear F11-20-039-01-RA (d 10.8, L 280, 7.5 coils; TÜV report E1020039); H&R 28780-1/-2 (~20 / 30 mm); AST 15–25; AC Schnitzer ~20; KW V3 352200EL 25–45 (axle envelope 770 / 980 kg). Ignore BC Racing's 39.2 N/mm. Evolve/Bilstein i3s dampers: no specs.

### Dampers and bump stops

Gas twin-tube; front strut with top pin and bottom clamp. No stroke, lengths, diameters or force curves found. **Start:** 0.3–0.4 critical, rebound ~3× compression at high piston speed.

| Part | Std | Sport | Mass (kg) |
| --- | --- | --- | --- |
| Front L damper | 31316880097 | 31316887105 | Std 2.588 (BMW); Monroe G9606 2.71 (mixes std and sport) |
| Front R damper | 31316880098 | 31316887106 | Std 2.71 (Monroe G9605); sport not found |
| Rear damper | 33526880101 | 33526887655 | Std 1.781 (BMW); sport not found (Monroe G2260 covers both) |

Other references: Bilstein B4 22-240057 / 22-240064 (front), 19-240084 (rear), Sachs 317 585; BMW rear 33526852231/232 and 33526867527/528.

Front bump stop 31336857729 (Febi 179915): PUR, ~75 mm long, 72 mm wide, **0.070 kg**. A 0.79 kg listing is probably a strut mount. Engagement and rate unknown.

### Anti-roll bars

- Front bar **31356799091** (60/94/120Ah, 8P21/22/41); diameter not published. A second front bar for 8P42 exists (page blocked). Links 31306862857/858, 235 mm.
- **Diameters unverified.** Catalog 27/16 (i3), 28/18 (i3s) [S33] conflicts with 25/19 and 28/20, which were traced to E30 / F-series parts; treat both sets as suspect. A 22 mm lead was a Kia/Hyundai bushing: discard.
- Rear bar existence **not confirmed** (BMW names only a front bar for sport).
- **jbeam placeholder:** 27 / 16 (i3), 28 / 18 (i3s). Measure the front bar; confirm a rear bar exists before modelling it.

### Kinematics

Motion ratios (0.96 F / 0.84 R) and unsprung mass (32 F / 40 R kg per corner) are **estimates**. Roll centres and bushing rates not found.

### Brakes

Hydraulic, vacuum-boosted with dedicated vacuum supply, DSC unit, DOT 4 LV, rear electric parking brake.

| Item | Value | Source |
| --- | --- | --- |
| Front disc 34116866293 | 280 × 20 vented (min 18–18.4); height 45; centre 67; inner 151. Listed 10.55–10.63 kg, **probably a pair** (~5.3 each, inferred) | S21, S64 |
| Rear disc 34216861013 | 280 × 10 **solid** (min 8.4); height 50; PCD 112; bolt bore 16.6; inner 155.3; 4.1–4.2 kg | S31, S64 |
| Front caliper 34116860269 / -270 | 1 floating piston, 54 mm. Aftermarket DRI 3292920: 1.66 kg net | S29, S64 Medium |
| Rear caliper 34216860005 [S30]; 34206883025 / -026 [S64] | 1 piston, 34 mm (ATE). 2.8 kg aluminium / 3.12 kg iron aftermarket; 5.0 and 7.80 kg listings implausible; side of -025 conflicts | S30, S64 |
| Parking-brake actuator 34216860007 / -008 | Left 0.588–0.59 kg; right not found (0.72 kg/pair generic) | S64 |
| Pads | Front 131 × 53–65 × 14; rear 123 × 46–48 × 16 | S21 |
| Master cylinder 34336858912 (alt. -911) | 0.531 kg; bore 23.8 mm (Bosch 0 204 800 000 cross-ref); a 25.4 listing is superseded | S58 |
| 100–0 km/h | **35.5 m** (~1.11 g), i3 120Ah, 155/70R19 | S37 Medium |
| 70–0 mph | 160 ft (2014 REx), 163 ft (2014 BEV), 177 ft (2017 BEV, EP600) | S41 |
| Skidpad (DSC off, 300 ft) | 0.80 g (2014 REx), 0.77 g (2017 BEV, EP600) | S41 |

Bias, ABS/DSC thresholds and cold/hot split: not found.

## 7. Wheels and tires

5×112, centre bore 66.6 mm, M14×1.25 conical-seat bolts, 140 Nm [S22, S23].

### Fitments

| Style | Front | Rear | Note |
| --- | --- | --- | --- |
| 427 | 5J×19 ET43, 155/70R19 | same | A 5.5J ET53 rear part (36116856438) also exists, not in the 10/2018 pairing |
| 428, 429 | 5J×19 ET43, 155/70R19 | 5.5J×19 ET53, 175/60R19 | |
| 430 (i3 option) | 5J×20 ET43, 155/60R20 80Q | 5.5J×20 ET53, 175/55R20 89Q XL | |
| 431 (i3s, or `0330`+`026N`) | 5.5J×20 ET33, 175/55R20 89T XL | 6J×20 ET39, 195/50R20 93T XL | |
| Winter | 155/70R19 88Q M+S XL on 5J×19 ET28 (wide arch) or ET43 | same | ET43 sits 20 mm F / 24 mm R further in than Style 431 under wide arches |

[S26, S52, S61]. Standard i3: 155/70R19 84Q.

### Wheel mass (kg, front / rear)

| Style | Preferred | Shop listings [S64] | Part numbers F / R |
| --- | --- | --- | --- |
| 427 | 7.20 / 7.50 (Low) [S47] | F 7.36 (11.34 = shipping) | 36116852053 / 36116856438 |
| 428 | 8.20 / 8.67 (Low) | F 8.2 | 36116856894 / -895 (winter IS28: 36106887937) |
| 429 | 8.90 / 9.15 (Low) | F 12.292 (likely boxed); R 9.10 | 36116856896 / -897 |
| 430 | **9.15 / 9.25** (maker) [S46] | F 11.110; R 9.4 or 11.32 | 36116856898 / -899 |
| 431 | Unknown (10.92 unverified) | F 11.80 jet black, probably boxed | Black 36116888010 / -011; polished 36116852080 / -081 |

RDCi sensor module 36106881890 (mass not found).

### Tires (Bridgestone Ecopia EP500)

| Size | Mass (kg) | Nominal OD (mm) | EU roll / wet | Other | BMW part no. |
| --- | --- | --- | --- | --- | --- |
| 155/70R19 84Q | 7.3–7.44 | 699.6 | B / B (one database: roll C) | 500 kg, 753 rev/mi | 36122352648 |
| 175/60R19 86Q | 7.7 | 692.6 | B / C | 530 kg, 764 rev/mi | 36122352651 |
| 155/60R20 80Q | 7.3 | 694.0 | C / C | 762 rev/mi, UTQG 440 AA | 36122352649 |
| 175/55R20 89T XL | 7.7 (85Q SL / 89Q XL: 8.2) | 700.5 | B / B | 756 rev/mi | 36122456506 (89T), 36122411336 (89Q) |
| 195/50R20 93T XL | 9.5–9.53 | 703.0 | B / B | 650 kg | 36122456507 |

Winter Blizzak LM-500 155/70R19 88Q: 36122410292. Noise 69 dB except 155/60R20 (not stated by S45). EP600 all-season was on the 2017 test car. No grip, cornering-stiffness, Crr or Pacejka data (~750 N/deg is unsourced); tune to 0.77–0.80 g.

**Wheel + tire per corner (derived):** 428 ~15.6 F / 16.4 R; 430 ~16.4 F / 17.0–17.5 R.

**Cold pressures**, placard `BMW 6895913`, all approved sizes [S63 High]: **2.5 / 2.8 bar** (36 / 41 psi) 2 persons; **2.7 / 3.0** (39 / 44) 4 persons. Older 60/94Ah: 2.3 / 2.8 and 2.8 / 3.2.

## 8. Parts, part numbers and masses

Items not covered above. "Listed only" = number appears in the lookup with no mass or dimensions; many also have no source there.

| Part | Number(s) | Data |
| --- | --- | --- |
| Front control arm L / R | 31106863739 / -740 | L: 2.368–2.40 kg, forged alu, 430 × 120 × 345 mm, M16×1.5 (teknorot, schmiedmann). R: mirror as assumption |
| Hub 33416867927 | listed as front, **probably rear** (group 33) | 2.827 kg (BMW), 2.8 (Dayco); a 3.48 kg, 143 mm listing may not be this part |
| Hub 31206874443 / 31208845775 | listed as rear, **probably front** (group 31); date split | 2.8 kg (Dayco) / not found |
| Front swivel bearing L / R | 31216852159 / -160 | listed only |
| Camber-correction bearings | 31216859113, -115 (L); -114, -116 (R) | ±30′ |
| Front axle support | 31106857710 | listed only |
| ARB support | 31306792207 | listed only |
| Front bump stop sport; pads top / lower | 31336854708; 31336852223 / -224 | listed only |
| Rear bump stop; pads lower / upper | 33536852241; 33536852239 / -240 | listed only |
| Rear wheel carrier | 33326852161 / -162 | listed only |
| Rear guide rod; wishbone / trailing arm | 33306867881 / -882; 33306867879 / -880 | listed only |
| Rear steering arm; camber link | 33326852269 / -270; 33306867883 / -884 | listed only |
| Rear eccentric bolt | 33306799031 | M14×1.5×82 (from request) |
| Brake booster; vacuum pump | 34336858913; 34336857405 | listed only |
| DSC hydraulic unit | 34515A374B5 | listed only |
| Pad sets with sensors | 34108860847, 34208860846 | listed only |
| Steering gear std / sport | 32105A43105 / -107 | listed only |
| Tie rods; tie-rod ends | 32216851409 / -410; 32106851411 / -412 | listed only |

## 9. Interior, cluster, exterior

**Interiors** (all leather wheel, column drive selector) [S27]:
- **Atelier:** dark, Aragats Grey Neutronic cloth, BMW i Blue stitching, kenaf trim, Andesite Silver matt, black panel.
- **Loft:** Electronic cloth/Sensatec in Carum Spice Grey with brown accent, light grey dash, Electronic Brown trim.
- **Lodge:** wool cloth with Solaric Brown leather, Carum Spice Grey nappa panel, dark oak (eucalyptus optional), Satin Silver wheel accent.
- **Suite:** Dark Truffle Vernasca leather, dark oak, Satin Silver accent.

Materials: kenaf, nearly 100 % recycled polyester, FSC eucalyptus/oak. Options: glass roof with wind deflector, i Blue belts, Harman Kardon (360 W, 12 speakers), Navigation Professional with Touch Controller, folding front armrest.

**Cluster:** 5.7 in colour TFT (S38; "5.5 in" is from salvage listings). Centre display 6.5 or 10.3 in. Parts 62105A08591 / 5A08590 / 8729431. Pre-LCI states: gear green, ready blue, off orange, 5-segment SOC bar, regen arrow reversed with "CHARGE" (LCI unverified) [S54]. Resolution (800×480 unverified), fonts, colours, warning and power-meter layouts: not found. BMW videos are reference only (all rights reserved).

**Paint:** Capparis White B85, Fluid Black C2W, Mineral Grey C2V (i Blue highlights); Melbourne Red C32, Imperial Blue C1W, Blue Ridge Mountain C4Z (Frozen Grey). Highlights on skirts and kidneys; black belt from bonnet over roof to rear. Earlier: Protonic Blue C01 among others [S27].

**Wheels:** 427–429 19", 430–431 20" (431 also Jet Black); some aero-closed, four i3-only. Sport package: 20", −10 mm, wide arches, gloss black sills.

**Lights** (parts listings, Medium):

| | Pre-LCI 2014–17 | LCI 2018–22 |
| --- | --- | --- |
| Head | Halogen H7 + LED U DRL; optional LED low / halogen high | Full LED; adaptive optional |
| Front bumper | Round fog/parking lamps | Horizontal LED indicator, LED fog/DRL |
| Rear | LED | Glass-integrated LED tailgate lamps (a part shared 2014–21) |
| Mirrors | LED indicators | same |

Dynamic brake lights standard; third brake light in spoiler [S53]. Rear bumper vs tailgate function split (EU/US): not found. Charge port right rear. Mirrors, wipers, badges, grille, charge-port animation: take from photos. Underbody: flat aluminium, battery centre, motor rear.

## 10. Sound

| Item | Finding | Source |
| --- | --- | --- |
| AVAS EU/AU | 0–20 km/h and reverse, fades above; ~50 dB(A) min at 10, 56 at 20, max 75 (2 m); pitch ≥0.8–1 % per km/h. Option `04U9` | S48, S62 |
| AVAS US/CA | Standstill to 30 km/h (18.6 mph); forum: fades ~20 mph | S17, S34, S49 |
| Character | BMW spokesperson: sci-fi starship turbine. Early version rose with speed, had a defeat button | S17 |
| Levels | 68 dB pass-by (i3s); 68.7 dB(A) inside at 130 km/h (i3) | S37 |
| Motor whine | No spectrogram. rpm ≈ speed × 9.665 ÷ tire circumference; f = 0.1 × rpm; hum noted at 30–50 km/h (Low) | Derived |
| Chimes, doors, indicator, charging | Not sourced; record or licence-checked samples | Gap |

Layer a rpm-pitched whine and an AVAS loop. Search: "BMW i3 120Ah onboard acceleration", "interior sound", "AVAS".

## 11. BeamNG implementation

BeamNG's electric shift-logic controller handles shifting and regen (`motorNames`, regen factors; PRND only) [S15]. Docs are incomplete: check property names against vanilla EV jbeam.

```
"vehicleController": {
  "shiftLogicName": "electricMotor",
  "motorNames": ["rearMotor"],
  "defaultRegen": 0.5,
  "brakeRegenCoef": 1
}
"rearMotor": {
  "torque": [["rpm","torque"],[0,250],[4775,250],[6000,199],[8000,149],[10000,119],[11400,105]],
  "maxRPM": 11400
}
```

- **i3s:** use its torque column, `maxRPM` ~12,000 (placeholder), limit 160 km/h in the controller.
- BeamNG torque is before friction; subtract friction terms for net [S16].
- Copy battery capacity, regen limit and energy-storage linking from a vanilla EV.
- **Regen targets:** no creep, one-pedal to 0, 50 kW max, decel as in section 4, brake lights at an assumed value within 0.7–1.3 m/s².
- Vanilla regen rises with speed; the community "Updated Shiftlogic" mod adds constant-torque/power regen and blending (check permissions) [S16].
- **Body (Low):** stiff cabin beams, high deform threshold relative to break strength; progressive aluminium Drive module; thermoplastic flexbodies with breakable mounts; breakGroups for skins and glass.
- **Workflow:** search vanilla zips for `electricMotor`; Blender → DAE, PBR, separate collision/LOD meshes; follow modding docs for textures and LOD.

## 12. Rejected values (do not re-import)

- Centre bore 72.6 (is 66.6); i3s power 137 kW (135); 50/50 or 45/55 weight split (48/52).
- Steering 15.0 or 14.2:1 (14:1); 0–60 mph 6.8 / 6.3 s (7.2 / 6.8). The source of these also had doubtful i3s track, clearance, spring rates and motion ratios.
- "All four discs vented" (rear is solid); i3s peak-power corner at 4775.
- ET28 is **valid** (official winter offset), despite having once been rejected.

## 13. Open items and next steps

**Open:** spring rates and sport spring numbers; damper dimensions and curves; bump-stop rates; motion ratios; ARB diameters and rear bar; alignment; ABS/DSC thresholds; bias; corner weights; CG height; roll centres; torsional stiffness; tire grip/Crr; some wheel and tire masses; brake blending and brake lights; battery limits; REx start SOC; torque above peak; i3s rpm limit and tests; cluster graphics; measured sound.

**Conflicts:** i3s rear track; 4775 vs 4800 rpm; motor OE number; ARB and alignment values; wheel masses; hub front/rear labels; 155/70R19 rolling-resistance label.

1. Measure the front ARB diameter; spring wire, OD, free length and coils (all four); read wheel style and weigh wheels/tires.
2. Four-corner weights and arch heights.
3. Check RealOEM by VIN for sport springs and the hub positions; BMW ETK group 36 for wheel masses.
4. Trace torque/power charts in S26.
5. OBD log: torque vs rpm, lift-off decel, brake-light trigger.
6. OCR training PDF 04_I01 (pp. 6–59) and owner's manual (REx SOC, brake lights, roller mode).
7. Photograph the cluster; record whine, AVAS, chimes, doors, charge port.
8. Validate against section 1.

Other references: BMW PressClub, bmwtechinfo, training PDFs ST1402, ST1851, 05/06_I01, I01 LCI; RealOEM, Leebmann24, PartsLink24; owner's manual; teardown and underbody photos (check licences).

## Sources

- S1 BMW USA 2019 spec sheet, press.bmwgroup.com/usa/article/attachment/T0285420EN_US/430486
- S2 BMW Canada 2019 guide, press.bmwgroup.com/canada/article/attachment/T0289550EN/421650
- S3 BMW REx media info 07/2016, press.bmwgroup.com/czech/article/attachment/T0259656CS/358544
- S4 BMW 2014 tech data, bmwtechinfo.bmwgroup.com/sib_attachments/B000114_Attachment_1_tech_data.pdf
- S5 BMW Latin America sheet, press.bmwgroup.com/latin-america-caribbean/article/attachment/T0285510EN/415638
- S6 BMW 2013 press kit, press.bmwgroup.com/global/article/attachment/T0143924EN/222601
- S7 openers.jp/en/car/car_news/1559403 · S8 evkx.net · S9 auto-data.net · S10 evspecifications.com, evspecs.org, arenaev.com
- S11 batterydesign.net/bmw-i3 · S12 autopadre.com, caredge.com · S13 autotijd.be · S14 ev-database.uk
- S15 BeamNG shiftLogic docs · S16 beamng.com forum and resource · S17 InsideEVs/dpa, Siemens AVAS paper, t3n/EnBW
- S18 carexpert.com.au · S19 Autocar, Detroit Bureau · S20 bmwblog LifeDrive
- S21 bremboparts.com/europe/en/catalogue/bmw-i3-i01-electric/000024378-1
- S22 koleso.ee/en/valuveljed/bmw/i3/254/i01-2017-2022/527 · S23 alloywheelsdirect.net, vehicles.threepiece.us
- S24/S25 two unsourced user-supplied reports (used only where cross-checked)
- S26 BMW Media Information 11/2018, press.bmwgroup.com/global/article/attachment/T0284828EN/421721/
- S27 BMW Nordic brochure 2020, bmw.dk/content/dam/bmw/marketNORDICS/common/Downloads/Kataloger/BMW_katalog_I01.pdf
- S28 Green Car Reports 7 Mar 2018 · S29 Skruvat.no · S30 Mekster.no · S31 UroTuning.com · S32 Euro NCAP 2013
- S33 BMWBLOG Mar 2020 · S34 mybmwi3.com · S35 r/BMWi3 2014 · S36 second research report (R-C)
- S37 adac.de/rund-ums-fahrzeug/autokatalog/marken-modelle/bmw/bmw-i3/
- S38 media.adtorqueedge.com/new-cars/bmw-nz/specs/bmw-i3-specifications.pdf; Scribd 554589244
- S39 mdpi.com/1996-1073/16/4/1657, mdpi.com/1996-1073/18/21/5802 · S40 BMW 03/2018 i3s catalog
- S41 caranddriver.com/reviews/a15078999/2017-bmw-i3-ev-test-review/ and a15107614
- S42 autodoc.parts/car-parts/coil-springs-10213/bmw/i3/i3-i01C, Febi · S43 Alvadi, Trodo · S44 Autodoc, RealOEM
- S45 Tire Reviews EU-label database, Bridgestone release · S46 fuchsfelge.com/en/diversity/wheel-overview/detail/bmw-i3-exclusive-forged-wheel-333.html
- S47 goingelectric.de/forum/viewtopic.php?t=86525 · S48 bmw.com.au · S49 nordicevhub.com · S50 researchgate.net/publication/323522409
- S51 fourth research report; ADAC, Motor Trend
- S52 autocatalogarchive.com/wp-content/uploads/2018/10/BMW-i3-i3s-2018-GER-.pdf
- S53 autocatalogarchive.com/wp-content/uploads/2020/05/BMW-i3-i3s-2020-UK.pdf
- S54 BMW training ST1403a (04_I01, 11_I01), archive.org BMWTechnicalTrainingDocuments · S55 ST1851 (Scribd) · S56 BMW 09/2018 spec table (Scribd 554589244)
- S57 ORNL FY16 EDT report; TU Graz / MDPI Energies 18-05928; Herrera, Univ. at Buffalo 2020
- S58 LLLParts, Leebmann24 (10140597, 10164646), kmotorshop.com/en/article-detail/view/262834, Mister-Auto, Summit
- S59 TireSize.com, CARiD, Megahjul, Tires-Easy · S60 firstev.de manual, EV-Database, Elbilradar, 2016 Quick Start Guide
- S61 EU type-approval registration, 2021 8P21 (High) · S62 BMW factory build sheet, 2021 8P21 (High) · S63 door-jamb placard BMW 6895913 (High)
- S64 Parts weight/dimension lookup, 8P21 built 04/2021 (retailer and aftermarket data, Low–Medium): lllparts.co.uk, autodoc, schmiedmann, emiauto.eu, buycarparts.co.uk, trodo.com, opieoils.co.uk, bmwpartshub.com, teknorot.com, euspares, bimmerguide.de. Some of its links point to unrelated parts (a DSC sensor page for struts and a swivel bearing, an E46 page for the ARB).
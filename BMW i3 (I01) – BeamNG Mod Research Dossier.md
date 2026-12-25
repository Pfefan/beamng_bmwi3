# BMW i3 (I01): General Dossier and BeamNG Reference

Data as of 24 Dec 2026. Covers all I01 variants. One reference configuration is detailed in section 15.

**Confidence:** High = official BMW or type approval. Medium = reputable third party. Low = estimate, derived or single source.
**`[8P21]`** = RealOEM, 8P21, EUR, LHD, built 09/2021. Do not carry to another variant without checking.
`[S#]` = source (end). R-C = quoted from a second-hand research report, not opened (S36–S60 too).
**Precedence:** BMW and type-approval data beat everything. Shop weights are often boxed or shipping weights.

## 1. Targets, coverage, readiness

**Calibrate against:** 0–100 km/h 7.3 / 6.9 s (i3 / i3s), 80–120 km/h 5.1 / 4.3 s, 100–0 km/h 35.5 m, skidpad about 0.78 g, axle split 48/52 and 47/53, ride frequency about 1.3 Hz front and 1.5 Hz rear.

| Variant | Specs | Parts checked | Gaps |
| --- | --- | --- | --- |
| i3 120Ah | Good | 8P21 09/2021: groups 31–34, 36 | Springs, alignment, damper data |
| i3s 120Ah | Good | Not on RealOEM | Torque above peak, parts |
| 60Ah / 94Ah / i3s 94Ah | Basic | None | Parts, chassis |
| REx | Basic | None | Mass per battery size, chassis |
| US and other regions | Minimal | None | Equipment, masses, parts |

| Area | Ready | Still missing | Effect if wrong |
| --- | --- | --- | --- |
| Body, dimensions, mass | ~95 % | i3s rear track | Negligible |
| Powertrain | ~80 % | i3s torque 4500–7000, rpm limit | Acceleration above ~100 km/h |
| Brakes | ~75 % | ABS/DSC thresholds, blending | Lock-up order, stability |
| Wheels, tyres | ~70 % | Grip, cornering stiffness, Crr | Understeer limit |
| Suspension | ~40 % | Rates, bars, dampers, alignment, motion ratios, CG | **Largest risk** |
| Regen, electrical | ~60 % | Decel curve, blending, limits | Lift-off feel |
| Interior, cluster, sound | ~40 % | Fonts, resolution, recordings | Immersion only |

(Readiness percentages are judgement calls.)

## 2. Variants

| Variant | Years | Battery gross / net | Output | EU / DIN mass | Notes |
| --- | --- | --- | --- | --- | --- |
| i3 60Ah | 2013–2016 | ~22 / 18.8 kWh | 125 kW / 250 Nm | 1270 / 1195 kg | Pre-LCI |
| i3 94Ah | 2016–2018 | 33.2 / 27.2 | 125 / 250 | ~1320 / ~1245 | REx DIN 1365 kg |
| i3s 94Ah | late 2017–2018 | 33.2 / 27.2 | 135 / 270 | ~1340 (Low) | Wide body, sport suspension |
| i3 120Ah | 2019–2022 | 42.2 / 37.9 | 125 / 250 | 1345 / 1270 | Optional `0330` Sports Package: i3s suspension, flares, Style 431, 150 km/h [S61, S62] |
| i3s 120Ah | 2019–2022 | 42.2 / 37.9 | 135 / 270 | 1365 / 1290 | Wide body, staggered 20" |
| REx | 2013–2022, by region | as BEV | +28 kW generator | about +140 kg (US) | 120Ah REx dropped in EU, sold in US (8P43/8P83) through 2021; Cd ~0.30 |

LCI from late 2017. Production ended mid-2022. Only a Japan facelift sheet is catalogued for regions [S7].

**Suggested mod build:** one 2019+ facelift body with i3, i3s, sport-package and REx configs. Earlier batteries change only mass, capacity and range.

## 3. Dimensions and performance (120Ah)

| Parameter | i3 | i3s |
| --- | --- | --- |
| Length / width / height (mm) | 4011 / 1775 / 1598 | 4006 / 1791 / 1590 |
| Width with mirrors (mm) | 2039 [S8, S9] | not found |
| Wheelbase (mm) | 2570 | 2570 |
| Track front / rear (mm) | 1571 / 1576 | 1592 / 1578 (rear Medium) |
| Overhang front / rear (mm) | 715 / 726 | 714 / 722 |
| Ground clearance (mm) | 139 | 131 |
| Max weight / payload (kg) | 1710 / 440 | 1730 / 440 |
| Max axle load front / rear (kg) | 770 / 965 | 770 / 980 |
| Unladen split front / rear (%) | 48 / 52 | 47 / 53 |
| Cd × area (m²) | 0.29 × 2.38 | 0.30 × 2.41 |
| Turning circle (m) | 9.86 (ADAC ~10.0) | 10.31 (ADAC ~10.3) |
| 0–60 / 0–100 km/h (s) | 3.8 / 7.3 | 3.7 / 6.9 |
| 0–60 mph (s) | 7.2 | 6.8 (REx i3s 7.6 in one test) |
| 80–120 km/h (s) | 5.1 | 4.3 |
| Top speed (km/h) | 150 | 160 |
| Power to weight, DIN (kg/kW) | 10.2 | 9.6 |

Mainly [S26, High]. Luggage 260–1100 L, 5 doors, 4 seats. ADAC i3 60–100 km/h 3.8 s. Loaded i3s: 1420 kg, 680 front / 740 rear (derived, Low–Medium).

**i3s rear track:** 1578 is from S26 but unconfirmed. The 10/2018 German catalog shows 1570 (i3: 1577) [S52]; Wikipedia says 1578.

**Construction:** CFRP passenger cell (Life module); aluminium Drive module with battery, motor, suspension and crash structure; injection-moulded thermoplastic skin; bolted and bonded; magnesium instrument-panel carrier; no B-pillar; rear-hinged rear doors. No I01 torsional stiffness found; do not borrow i8 or Audi A8 figures.

**Crash:** Euro NCAP 2013, 4 stars (adult 86 %, child 81 %, pedestrian 57 %, safety assist 55 %) [S32]. Weak points: bonnet edge / A-pillar for pedestrians, rear belt reminder, side-pole chest protection. Side barrier scored maximum.

## 4. Powertrain

| Parameter | Value (i3 / i3s) |
| --- | --- |
| Motor | Rear-mounted hybrid synchronous PM, 6 pole pairs, integrated power electronics |
| Code | IB1P25B (`P5`); IB1P23M0 appears identical. OE 12358629034 (also 12377626081 / -083) vs 12 35 5 A07 A83 unresolved |
| Peak power / torque (High) | 125 kW / 250 Nm; 135 kW / 270 Nm |
| Peak-power speed | 4775–4800 rpm; i3s 7000 rpm |
| Torque plateau | 0–4775; i3s 0–4500 rpm |
| Continuous (30 min) | 75 kW at 4800 rpm, both |
| Gear ratio (High) | 9.665:1, two-stage helical |
| Max rpm | i3 ~11,400 (Medium, academic). i3s not published; needs ~11,700–12,000 for 160 km/h |
| DC link / phase current | 250–400 V / 400 A; ~530 A DC locked rotor at 250 Nm |
| Back-EMF | 275 V peak at 11,400 rpm (2016 car) [S57] |
| Efficiency | Motor >94 % at ~2500–9000 rpm above ~125 Nm; inverter 88–99 % |
| Electrical frequency | f (Hz) = 0.1 × rpm |

| rpm | 0 | 4500 | 4775 | 5000 | 6000 | 7000 | 8000 | 10000 | 11400 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| i3 (Nm) | 250 | 250 | 250 | 239 | 199 | 170 | 149 | 119 | 105 |
| i3s (Nm) | 270 | 270 | 257 | 246 | 210 | 184 | 161 | n/e | n/e |

High: i3 to 4775; i3s to 4500 and at 7000. The rest is Low (interpolation / constant power). i3s power rises from 127 kW at 4500 to 135 kW at 7000. Trace the S26 chart to confirm.

### Regen and pedal

| Item | Finding |
| --- | --- |
| Max regen | 50 kW [S26, High] |
| Creep | None (R-C) |
| Low speed | Brakes to standstill (R-C) |
| Lift-off decel | ~0.75 m/s² at 100 km/h; 1.25–1.75 below 60 (early test car, Low) [S50] |
| Pedal zones | Deceleration, coasting, acceleration. Early car: no coasting below ~6 km/h [S50, S60] |
| Eco Pro | Pedal detent ~56 mph, can be pushed through; adjustable 50–80 mph [S28] |
| Brake lights | R13-H: required above 1.3 m/s², optional 0.7–1.3, prohibited below 0.7. BMW threshold unknown |
| Blending | Not documented; make tunable |

### REx

647 cc inline twin, BMW Motorrad derived, W20K06A / W20K06U0, 79 × 66 mm, 10.6:1, 28 kW at 5000 rpm, 56 Nm at 4500, 9 L tank (filler right front fender). Generator only, **beside the motor over the rear axle** [S3, S7, S19]. Hold charge below 75 % SOC (UK 2016); US 2019 cars reportedly need coding (Low). Auto-start SOC unconfirmed (~6.5 %, one blog). Charge-sustaining adds ~0.9 s to 0–60 mph (94Ah era) [S41].

## 5. Battery, charging, electrical

| Parameter | Value |
| --- | --- |
| 120Ah pack | 352 V, 120 Ah, 96s1p, 8 modules × 12, Samsung SDI NCM622 |
| Pack mass | 274 kg (ADAC; others 278 / 290); 94Ah 256; 60Ah ~230 (Low) |
| Pack size / place | ~1660 × 964 × 174 mm, underfloor |
| DC charge | 50 kW max (49 peak, ~46–47 average 10–80 % in ~36 min), sharp taper above 80 % |
| AC charge | EU 11 kW three-phase; US 7.4 kW optional, 1.2 kW standard |
| 0–80 % | DC ~45 min; 11 kW ~3.1 h; 3.7 kW ~9.4 h; 2.4 kW ~15 h |
| 0–100 % at 11 kW | ~4 h 15 (EV database; ADAC's 192 min is 0–80 %, matching ~3.1 h above) |
| Range (120Ah) | EPA 153 mi; WLTP 285–310 km (i3), 270–285 (i3s), provisional; NEDC 359 / 330–345 |
| Consumption | 13.1 / 14.0–14.6 kWh/100 km; real world ~146–168 Wh/km (Low) |
| Thermal | Active cooling; battery heating only with seat heating (`0494`); heat pump optional (`04T9`, R1234yf `08R9`) |
| 12 V | 20 Ah AGM (`A020`) |

## 6. Suspension and steering

| Item | Value |
| --- | --- |
| Front | Aluminium single-joint MacPherson strut, anti-dive, coil spring, anti-roll bar |
| Rear | Aluminium five-link on Drive module. `[8P21]`: spring mounted in a strut with the damper; 4 eccentric bolts in total. S26 says "separate coil springs": verify on the car |
| Sport suspension | 10 mm lower, firmer springs and dampers, own steering torque map, arch trims [S27, S40] |
| Steering | EPS (Nexteer rack), 14:1, ~2.5–2.7 turns; standard and sport gear differ `[8P21]`, ratio of each unknown. 12 V window 9–16 V |
| DSC | Not fully switchable in normal driving. Roller mode: DSC, ABS and regen off (confirmed on an 8P21 vehicle, 24 Dec 2026; other variants not checked) |

### Alignment

No factory sheet. Conflicts: caster +5.5° or ~+7°; toe +0.18° or ~0; rear camber −1.6 to −1.75°; front camber −0°20′ (i3) / −0°30′ (i3s), forum, Low. Rear adjusts by eccentrics; which arm sets camber and which toe is unconfirmed. Front camber needs ±30′ correction bearings.

### Springs

No OE rates or current part numbers found. BMW selects by VIN and option weight; the `[8P21]` diagrams show no spring number. Front std 31336867117 / -118 is listed for cars **without** S model / heat pump.

| Spring | Wire (mm) | OD (mm) | Free length (mm) | Coils | Mass (kg) |
| --- | --- | --- | --- | --- | --- |
| Front std (SUPLEX 06498, SPIDAN 87286, KYB RA1403, Monroe SP4596) | 10.5 (Apec ACS2469: 11) | 116–117 | 319–323 | 5.7 | 1.24–1.44 |
| Front SUPLEX 06617 / SP4631 (trim unconfirmed) | 10.5 | 119 | 309–312 | 5.7 | 1.30–1.44 |
| Front heavy (Eibach R23219) | 10.8 | | 313 | | |
| Rear SUPLEX 06499 | | 107 | 343 | | 1.40 |
| Rear SUPLEX 06500 / SPIDAN 87288 | 10.8 | 105 | 331 | | 1.50 |
| Rear SUPLEX 06618 / SACHS 992 516 | | | 320 | | 1.30 |
| Rear KYB RA5363 | 10.0 | 103 | 354 | | 1.29 |
| Rear KYB RA5794 / RA5795 | 10.2 | 108 / 105 | 323 | | 1.40 / 1.30 |
| Rear range (Eibach R23221–R23224) | 10.0–11.0 | ~105 | 304–354 | 6.5–7.5 | |

**Lowering (not OE):** Eibach Pro-Kit E10-20-039-01-22 (10–20 mm; front wire 11.2, length 255); rear F11-20-039-01-RA (10.8, 280, 7.5 coils; TÜV E1020039); H&R 28780-1/-2 (~20 / 30 mm); AST 15–25; AC Schnitzer ~20; KW V3 352200EL 25–45 mm.

**Derived rates (Low).** k = G·d⁴ / (8·D³·Na), G = 80,000 N/mm², D = OD − wire, Na = active coils (assumed).

| Reference | d / OD | Assumed Na | k (N/mm) |
| --- | --- | --- | --- |
| Front std | 10.5 / 116.5 | 3.7–4.7 | 22–28 |
| Front heavy (Apec) | 11.0 / 116.5 | 4.0 | 31 |
| Front lowering (OD assumed) | 11.2 / 116.5 | 4.0 | 34 |
| Rear KYB RA5363 | 10.0 / 103 | 5.5–6.0 | 21–23 |
| Rear KYB RA5794 | 10.2 / 108 | 5.5 | 21 |
| Rear SUPLEX 06500 | 10.8 / 105 | 5.0–6.0 | 27–33 |

**Sim start (i3 120Ah, DIN 1270 kg, motion ratio 0.96 F / 0.84 R, unsprung 32 F / 40 R kg per corner, all estimates):**

| Spring F / R (N/mm) | Ride frequency F / R (Hz) |
| --- | --- |
| 24 / 30 | 1.43 / 1.36 |
| 20 / 37 | 1.31 / 1.51 (matches target better) |

Test both. i3s: +10–15 % (estimate).

### Dampers and bump stops

| Part `[8P21]` | Standard | Sports package (P330A) | Mass (kg) |
| --- | --- | --- | --- |
| Front damper L / R | 31316880097 / 098 | 31316887105 / 106 (**R confirmed on 8P21 car: `VR 6887106 02`, 25 Dec 2026**) | Std L 2.59, R 2.71; sport not found |
| Rear damper | 33526880101 | 33526887655 (also i3s) | Std 1.78 |
| Front bump stop | 31336857729 | 31336854708 | Std 0.07 (~75 long × 72 mm, PUR) |
| Rear auxiliary damper | 33536852241 | no separate row | |

Gas twin-tube; front strut has top pin and bottom clamp. No stroke, force curves or rates. Start: 0.3–0.4 of critical damping, rebound ~3 × compression at high speed. Aftermarket refs: Bilstein B4 22-240057 / 22-240064 (front), 19-240084 (rear), Sachs 317 585.

### Anti-roll bars

- Front: 31356799091 (tubular/hollow steel), the only bar listed for `[8P21]` (also listed for 60/94/120Ah). This conflicts with BMW's "stiffer front bar" for sport suspension. A second bar exists for 8P42. Links 31306862857 / 858, 235 mm, strut-mounted.
- Rear: **confirmed absent visually** on the 09/2021 `8P21` (`0330`) car (25 Dec 2026) and absent in `[8P21]` lists. BMW names only a front bar. Other variants' parts not checked.
- Diameter: **measured `27.62 mm` OD (coated)** on the `8P21` (`0330`) car (25 Dec 2026; matches forum-measured i3s front 27.75 mm [S66] and catalog 27–28 mm [S33]; rules out 22 mm on `0330`). Standard non-sport bar diameter remains unverified (~22 mm quoted).
- Sim: no rear bar. Use 27–27.6 mm tubular front bar on `0330` / i3s.

## 7. Brakes

Hydraulic, vacuum boosted, DSC, rear electric parking brake, DOT 4 LV.

| Item `[8P21]` unless noted | Value |
| --- | --- |
| Front disc 34116866293 | 280 × 20 vented (min 18–18.4); height 45; centre 67; inner 151; ~10.6 kg listed, probably a pair |
| Rear disc 34216861013 | 280 × 10 solid (min 8.4); height 50; PCD 112; bore 16.6; inner 155.3; 4.1–4.2 kg |
| Front caliper 34116860269 / 270 | 1 floating piston, 54 mm (Medium); aftermarket 1.66 kg |
| Rear caliper 34206883025 / 026 | 1 piston, 34 mm (ATE); 2.8 kg alu, 2.8–3.1 kg iron/steel (shop) |
| Carriers | Front 34106864763 / 764; rear 34216860404 |
| Parking-brake actuators | 34216860007 / 008, ~0.59 kg |
| Pads (size, mm) | Front 131 × 53–65 × 14; rear 123 × 46–48 × 16 |
| Master cylinder 34336858911 | Bore 23.8 mm, 0.53 kg; -912 listed elsewhere |
| Booster; vacuum pump | 34336858913; 34336857405 |
| DSC hydraulic unit; control unit | 34515A374B5; 34525A374B6 |
| Braking | 100–0 km/h 35.5 m (i3 120Ah) [S37]. 70–0 mph: 160 ft (2014 REx), 163 ft (2014 BEV), 177 ft (2017 BEV) [S41] |
| Skidpad, DSC off | 0.80 g (2014 REx), 0.77 g (2017 BEV) [S41] |

34216860005 is claimed equivalent to 34206883025 (research report, unverified).

**Bias:** not published. Derived static hydraulic value (54 / 34 mm pistons, equal pad friction): 71.6 % front at equal effective radius, 70.6 % with estimated radii 111 / 116.5 mm. Ignores DSC distribution and regen.

## 8. Wheels and tyres

5×112, centre bore 66.6 mm, M14×1.25 conical-seat bolts (36136890324), 140 Nm. RDCi module 36106881890.

| Style | Front `[8P21]` | Rear `[8P21]` | Tyres F / R | Part numbers F / R | Mass F / R kg (Low) |
| --- | --- | --- | --- | --- | --- |
| 427, 19" | 5J ET43 | 5J ET43; 5.5J ET53 mixed | 155/70R19 / same or 175/60R19 | 36116852053 / 36116856438 | 7.2 / 7.5 |
| 428, 19" | 5J ET43 | 5.5J ET53 | 155/70R19 / 175/60R19 | 36116856894 / 895 | 8.2 / 8.7 |
| 429, 19" | 5J ET43 | 5.5J ET53 | 155/70R19 / 175/60R19 | 36116856896 / 897 | 8.9 / 9.2 |
| 430, 20" | 5J ET43 | 5.5J ET53 | 155/60R20 / 175/55R20 | 36116856898 / 899 | 9.15 / 9.25 (maker) |
| 431, 20" | 5.5J ET33 | 6J ET39 | 175/55R20 / 195/50R20 | black 36116888010 / 011; polished 36116852080 / 081 | unknown (~11.8 shop, probably boxed) |
| Winter, sports package | 5J ET28 | 5J ET28 | 155/70R19 | 36106887937 (×4) | unknown |

**Winter offsets:** narrow-arch i3 uses ET43; wide-arch cars list ET28 [S26]. ET28 sits 15 mm further out than ET43 (+30 mm track per axle). ET43 sits 20 mm front / 24 mm rear further in than Style 431. Read the offset on the rim.

| Ecopia EP500 | Mass (kg) | Outer dia. (mm) | EU roll / wet | BMW part no. |
| --- | --- | --- | --- | --- |
| 155/70R19 84Q | 7.3–7.4 | 699.6 | B / B (one database: roll C) | 36122352648 |
| 175/60R19 86Q | 7.7 | 692.6 | B / C | 36122352651 |
| 155/60R20 80Q | 7.3 | 694.0 | C / C | 36122352649 |
| 175/55R20 89T XL | 7.7–8.2 | 700.5 | B / B | 36122456506 (89Q: 36122411336) |
| 195/50R20 93T XL | 9.5 | 703.0 | B / B | 36122456507 |

Winter: Blizzak LM-500 155/70R19 88Q, 36122410292. No grip, cornering stiffness, Crr or Pacejka data; tune to 0.77–0.80 g.

**Wheel + tyre per corner (derived):** 428 ~15.6 F / 16.4 R; 430 ~16.4 F / 17.0–17.5 R.

**Cold pressures**, placard 6895913 [S63, High]: 120Ah 2.5 / 2.8 bar (2 persons), 2.7 / 3.0 (4 persons). Older 60/94Ah: 2.3 / 2.8 and 2.8 / 3.2.

## 9. Parts and masses `[8P21]`

| Part | Number(s) | Mass / note |
| --- | --- | --- |
| Front hub | 33416867927 | 2.8–3.6 kg. Some shops label it rear |
| Rear hub | 31208845775; 31206874443 up to 06/2022 | ~2.8 kg; screws 31206874581 |
| Front axle support; reinforcement panel | 31106857710; 31106858282 | |
| Front control arm L / R | 31106863739 / 740 | ~2.4–2.7 kg; forged alu, 430 × 120 × 345 mm (L) |
| Front carrier L / R | 31216852159 / 160 | camber bearings 31216859113, -115 (L); -114, -116 (R) |
| Front guide support; spring pads top / lower | 31306896309; 31336852223 / 224 | |
| ARB support | 31306792207 | |
| Rear wheel carrier L / R | 33326852161 / 162 | |
| Rear guide rod | 33306867881 / 882 | ~2.5–2.7 kg (shipping) |
| Rear wishbone / trailing arm | 33306867879 / 880 | ~2.6 kg (shop). Both diagram positions use both numbers; check stamp |
| Rear steering arm; camber link | 33326852269 / 270; 33306867883 / 884 | |
| Rear eccentric bolt; washer; nut | 33306799031 (M14×1.5×82); 33306786187; 31106890194 | 4 each |
| Rear guide support L / R; spring pads lower / upper | 33506852227 / 228; 33536852239 / 240 | |
| Steering gear std / sport | 32105A43105 / 107 | |
| Steering column; spindle; double joint | 32306865576; 32306864555; 32306864587 | |
| Tie rods; ends | 32216851409 / 410; 32106851411 / 412 | |
| Brake pad kits front / rear (with sensors) | 34108860847 / 34208860846 | |
| DSC wheel sensors front / rear | 34526865793 / 795 (794 / 796 with driver assist) | |

## 10. Interior, cluster, exterior

**Interiors** (leather wheel, column drive selector) [S27]:
- Atelier: dark, Aragats Grey Neutronic cloth, blue stitching, kenaf trim, Andesite Silver matt.
- Loft: Electronic cloth/Sensatec in Carum Spice Grey, brown accent, light grey dash.
- Lodge: wool with Solaric Brown leather, grey nappa panel, dark oak (eucalyptus optional).
- Suite: Dark Truffle Vernasca leather, dark oak, Satin Silver accent.

Options: glass roof with wind deflector, i Blue belts, Harman Kardon (360 W, 12 speakers), Navigation Professional with Touch Controller, folding armrest.

**Cluster:** 5.7 in colour TFT; centre display 6.5 or 10.3 in. Parts 62105A08591 / 5A08590 / 8729431. Pre-LCI states: gear green, ready blue, off orange, 5-segment SOC bar, regen arrow reversed with "CHARGE" [S54]. LCI unverified; resolution, fonts and warning layouts not found. BMW videos are reference only.

**Paint:** Capparis White B85, Fluid Black C2W, Mineral Grey C2V, Melbourne Red C32, Imperial Blue C1W, Blue Ridge Mountain C4Z; earlier Protonic Blue C01 and others. Black belt from bonnet over roof to rear; highlights on skirts and kidneys.

**Wheels:** some aero-closed, four i3-only; 431 also in Jet Black. Sport package: 20", −10 mm, wide arches, gloss black sills.

| Lights | Pre-LCI 2014–17 | LCI 2018–22 |
| --- | --- | --- |
| Head | H7 halogen + LED U DRL; optional LED | Full LED; adaptive optional |
| Front bumper | Round fog/parking lamps | Horizontal LED indicator, LED fog/DRL |
| Rear | LED | Glass-integrated LED tailgate lamps |

Dynamic brake lights; third brake light in spoiler. Mirror LED indicators. Charge port right rear. Underbody flat aluminium. Take mirrors, wipers, badges, grille and charge-port animation from photos.

## 11. Sound

| Item | Finding |
| --- | --- |
| AVAS EU/AU (`04U9`) | 0–20 km/h and reverse, fades above; ~50 dB(A) min at 10, 56 at 20, max 75 (2 m); pitch ≥0.8–1 % per km/h |
| AVAS US/CA | Standstill to 30 km/h; reportedly fades ~20 mph |
| Character | Sci-fi starship turbine (BMW spokesperson); early version rose with speed and had a defeat button |
| Levels | 68 dB pass-by (i3s); 68.7 dB(A) inside at 130 km/h (i3) [S37] |
| Motor whine | f = 0.1 × rpm; rpm = wheel rpm × 9.665; hum noted at 30–50 km/h (Low). No spectrogram |
| Chimes, doors, indicator, charging | Not sourced |

Layer an rpm-pitched whine with an AVAS loop. Search: "BMW i3 120Ah onboard acceleration", "interior sound", "AVAS".

## 12. BeamNG implementation

The electric shift-logic controller handles shifting and regen [S15]. Docs are incomplete: check property names against a vanilla EV jbeam.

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

- i3s: its torque column, `maxRPM` ~12,000 (placeholder), limit 160 km/h.
- BeamNG torque is before friction; net = torque minus friction terms [S16].
- Copy battery capacity, regen limit and energy-storage linking from a vanilla EV.
- Regen: no creep, one-pedal to zero, 50 kW max, decel as in section 4, brake lights within 0.7–1.3 m/s².
- Vanilla regen rises with speed; the community "Updated Shiftlogic" mod adds constant-torque/power regen and blending (check permissions) [S16].
- Chassis: five-link rear, spring on damper, no rear bar (confirmed only by 8P21 parts lists).
- Body (Low): stiff CFRP cell; progressive aluminium Drive module; battery floor stiffest, lowest mass; thermoplastic flexbodies with breakable mounts; breakGroups for skins and glass.
- Workflow: search vanilla zips for `electricMotor`; Blender → DAE, PBR, separate collision and LOD meshes.

## 13. Rejected values (do not re-import)

- Centre bore 72.6 (is 66.6); i3s power 137 kW (135); weight split 50/50 or 45/55.
- Steering 15.0 or 14.2:1 (14:1); 0–60 mph 6.8 / 6.3 s (7.2 / 6.8).
- "All four discs vented" (rear is solid).
- i3s peak-power corner at 4775 rpm (torque holds to 4500; peak power at 7000).
- Height 1578 / 1570 mm (1598 / 1590).
- 33306786187 as the eccentric bolt (it is the washer; bolt 33306799031). Nut 31106768886 (RealOEM: 31106890194).
- ET28 is **valid**, although once rejected.

## 14. Conflicts, open items, measurement

**Conflicts:** i3s rear track; rear strut layout (S26 vs RealOEM); front bar (same number vs "stiffer"); motor OE number; alignment; wheel masses; rear caliper and trailing arm sides; 155/70R19 rolling label. Hubs follow the RealOEM diagrams, though some shops differ.

**Date:** RealOEM filter 09/2021; earlier parts lookup 04/2021 [S64]. Check the B-pillar label and recheck date-dependent parts.

**Open:** spring rates and numbers, damper curves, bump stop rates, motion ratios, bar diameters, alignment, steering ratios, CG height, corner weights, roll centres, tyre data, ABS/DSC thresholds, regen blending, torsional stiffness, torque above peak, i3s rpm limit, cluster graphics, sound.

| To find | Method |
| --- | --- |
| Spring rate | Measure wire, OD and active coils, or press 20–30 mm with a load cell |
| Damper curves | Shock dyno, 0.02–0.50 m/s, bump and rebound |
| Bump stop rate | Press in 5 mm steps with a load cell |
| Motion ratio | Spring removed, raise hub in 10 mm steps; damper travel / wheel travel |
| Corner weights, CG height | Weigh level, then raise one axle 300–400 mm with suspension locked. h = r_wheel + ΔW·L / (W·tan θ) |
| Steering ratio | Steering wheel angle / mean road wheel angle on turn plates |
| Alignment | Four-wheel printout; turn one eccentric at a time and note what changes |
| Bias, regen cutoff | Log pressure vs deceleration; Roller mode removes regen (and ABS), closed area only |
| Wheel, tyre weights | Scale (±0.05 kg) at tyre change |

Also run RealOEM (groups 31–36) for an i3s, 94Ah, 60Ah and REx, and ask a BMW parts counter for spring numbers by VIN. Then validate the sim against section 1.

## 15. Reference configuration: i3 120Ah, 8P21

LHD, EUR, built 09/2021 (see date note). Build sheet: `0330` Sports Package, `026N` wheels, `04T9` heat pump [S62]. Verified on car (25 Dec 2026): front right damper `31316887106` (`VR 6887106 02`, P330A), front tubular ARB `27.62 mm` OD (strut-mounted drop links), **no rear ARB**, flat underbody panel. Do not assume the standard front springs. Check the fitted wheels and winter offset.

## Sources

- S1 BMW USA 2019 spec sheet, press.bmwgroup.com/usa/article/attachment/T0285420EN_US/430486
- S2 BMW Canada 2019 guide, press.bmwgroup.com/canada/article/attachment/T0289550EN/421650
- S3 BMW REx media info 07/2016, press.bmwgroup.com/czech/article/attachment/T0259656CS/358544
- S4 BMW 2014 tech data, bmwtechinfo.bmwgroup.com/sib_attachments/B000114_Attachment_1_tech_data.pdf
- S5 press.bmwgroup.com/latin-america-caribbean/article/attachment/T0285510EN/415638
- S6 BMW 2013 press kit, press.bmwgroup.com/global/article/attachment/T0143924EN/222601
- S7 openers.jp/en/car/car_news/1559403 · S8 evkx.net · S9 auto-data.net · S10 evspecifications.com, evspecs.org, arenaev.com
- S11 batterydesign.net/bmw-i3 · S12 autopadre.com, caredge.com · S13 autotijd.be · S14 ev-database.uk
- S15 BeamNG shiftLogic docs · S16 beamng.com forum and resources · S17 InsideEVs/dpa, Siemens AVAS paper, t3n/EnBW
- S18 carexpert.com.au · S19 Autocar, Detroit Bureau · S20 bmwblog LifeDrive
- S21 bremboparts.com/europe/en/catalogue/bmw-i3-i01-electric/000024378-1
- S22 koleso.ee/en/valuveljed/bmw/i3/254/i01-2017-2022/527 · S23 alloywheelsdirect.net, vehicles.threepiece.us
- S24/S25 two unsourced secondary reports (used only where cross-checked)
- S26 BMW Media Information 11/2018, press.bmwgroup.com/global/article/attachment/T0284828EN/421721/
- S27 BMW Nordic brochure 2020, bmw.dk/content/dam/bmw/marketNORDICS/common/Downloads/Kataloger/BMW_katalog_I01.pdf
- S28 Green Car Reports 7 Mar 2018 · S29 Skruvat.no · S30 Mekster.no · S31 UroTuning.com · S32 Euro NCAP 2013
- S33 BMWBLOG Mar 2020 · S34 mybmwi3.com · S35 r/BMWi3 2014 · S36 second research report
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
- S58 LLLParts, Leebmann24, kmotorshop.com/en/article-detail/view/262834, Mister-Auto, Summit
- S59 TireSize.com, CARiD, Megahjul, Tires-Easy · S60 firstev.de manual, EV-Database, Elbilradar, 2016 Quick Start Guide
- S61 EU type-approval registration, 2021 8P21 · S62 BMW factory build sheet, 2021 8P21 · S63 door-jamb placard 6895913
- S64 parts weight lookup, 8P21 dated 04/2021: lllparts.co.uk, autodoc, schmiedmann, emiauto.eu, buycarparts.co.uk, trodo.com, opieoils.co.uk, bmwpartshub.com, teknorot.com, euspares, bimmerguide.de (some links point to unrelated parts)
- S65 RealOEM, 8P21 EUR 09/2021, groups 31, 32, 33, 34, 36, retrieved 24 Dec 2026 (the `[8P21]` entries)
- S66 second AI research update (unchecked third-party claims)
- S67 third AI research report, 24 Dec 2026 (unchecked; used for derived spring rates, some shop weights, caliper equivalence, measurement methods)
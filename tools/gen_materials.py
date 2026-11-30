#!/usr/bin/env python3
"""Generates main.materials.json for the BMW i3 mod.

Session 13 CRITICAL FIX: the mapTo names now match the DAE material names
EXACTLY (clean FBX names: "CarPaint", not "CarPaint Material"). The old
" Material" suffix caused every lookup to fail in game:
    [NO-MATERIAL] Unable to find material mapping to: CarPaint in unknown

All 41 FBX materials are covered + a "defaultmaterial" alias. Texture wiring
follows the FBX Material->Texture connections:
    ExteriorOST.jpg      -> GlassTextured (window trim), LogoDFS (badges)
    PlasticRecycledDFS   -> intPlasticRecycle
    LeatherBMP.jpg       -> intLeatherLt
    FabricDFS.jpg        -> intFabric
    InteriorDFS.jpg      -> intTexButtons, intTexDevices
    PatternDFS.jpg       -> intSatellites
    WheelBMP.jpg         -> WheelLogo, WheelBrakeDisk
    (LightsBMP/Carpet textures are bump-only in the FBX -> plain colors here)

Run: python3 gen_materials.py <outdir>       Output: <outdir>/main.materials.json
"""
import sys, os, json

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# stage-0 PBR properties per material (clean FBX names!)
S = {
    # ---- exterior paint / trim ----
    "CarPaint": {  # BMW i3 launch colour "Solar Orange"
        "baseColorFactor": [0.82, 0.36, 0.10, 1],
        "metallicFactor": 0.15, "roughnessFactor": 0.35,
    },
    "CarPaintBlack": {"baseColorFactor": [0.015, 0.015, 0.016, 1], "metallicFactor": 0.0, "roughnessFactor": 0.4},
    "Plastic": {"baseColorFactor": [0.13, 0.13, 0.13, 1], "metallicFactor": 0.0, "roughnessFactor": 0.75},
    "PlasticDkPlain": {"baseColorFactor": [0.09, 0.09, 0.09, 1], "metallicFactor": 0.0, "roughnessFactor": 0.8},
    "BlackPlain": {"baseColorFactor": [0.02, 0.02, 0.02, 1], "metallicFactor": 0.0, "roughnessFactor": 0.9},
    # ---- metals ----
    "Chrome": {"baseColorFactor": [0.85, 0.86, 0.88, 1], "metallicFactor": 1.0, "roughnessFactor": 0.08},
    "Aluminum": {"baseColorFactor": [0.66, 0.67, 0.69, 1], "metallicFactor": 0.9, "roughnessFactor": 0.35},
    "ChromeLightsBump": {"baseColorFactor": [0.75, 0.76, 0.78, 1], "metallicFactor": 1.0, "roughnessFactor": 0.12},
    # ---- glass (translucent) ----
    "GlassWinds": {"baseColorFactor": [0.62, 0.70, 0.74, 1], "metallicFactor": 1.0, "roughnessFactor": 0.05,
                   "opacityFactor": 0.35},
    "GlassTextured": { 
        "baseColorMap": "/vehicles/bmwi3/art/ExteriorOST_glass.jpg",
        "metallicFactor": 0.25, "roughnessFactor": 0.2, "opacityFactor": 0.6,
    },
    "GlassLights": {"baseColorFactor": [0.80, 0.83, 0.86, 1], "metallicFactor": 1.0, "roughnessFactor": 0.05,
                    "opacityFactor": 0.45},
    "GlassLightsDkBump": {"baseColorFactor": [0.22, 0.23, 0.25, 1], "metallicFactor": 1.0, "roughnessFactor": 0.1,
                          "opacityFactor": 0.75},
    "GlassLightsLtBump": {"baseColorFactor": [0.88, 0.90, 0.92, 1], "metallicFactor": 1.0, "roughnessFactor": 0.05,
                          "opacityFactor": 0.5},
    "GlassRed": {"baseColorFactor": [0.65, 0.04, 0.02, 1], "metallicFactor": 1.0, "roughnessFactor": 0.08,
                 "opacityFactor": 0.7},
    "GlassLightsLamp": {"baseColorFactor": [0.92, 0.93, 0.9, 1], "metallicFactor": 1.0, "roughnessFactor": 0.05,
                        "opacityFactor": 0.6},
    "HdLightsLens": {"baseColorFactor": [0.90, 0.92, 0.94, 1], "metallicFactor": 1.0, "roughnessFactor": 0.04,
                     "opacityFactor": 0.4},
    "HdLightsLens_low": {"baseColorFactor": [0.98, 0.98, 1.0, 1], "emissiveFactor": [0.96, 0.97, 1.0],
                         "emissiveIntensityNits": 12000, "roughnessFactor": 0.1},
    "HdLightsLens_high": {"baseColorFactor": [1.0, 1.0, 1.0, 1], "emissiveFactor": [1.0, 0.99, 1.0],
                          "emissiveIntensityNits": 28000, "roughnessFactor": 0.1},
    # ---- lights / emissive ----
    "LampIllum": {"baseColorFactor": [0.85, 0.87, 0.90, 1], "metallicFactor": 0.2, "roughnessFactor": 0.2},
    "LampIllum_drl": {"baseColorFactor": [0.98, 0.98, 1.0, 1], "emissiveFactor": [0.95, 0.97, 1.0],
                      "emissiveIntensityNits": 6000, "roughnessFactor": 0.15},
    "LampIllumTail": {"baseColorFactor": [0.6, 0.03, 0.02, 1], "emissiveFactor": [1, 0.06, 0.02, 1],
                      "emissiveIntensityNits": 150, "roughnessFactor": 0.2},
    # ---- badges / accents ----
    "LogoDFS": {  # exterior badge atlas
        "baseColorMap": "/vehicles/bmwi3/art/ExteriorOST.jpg",
        "metallicFactor": 0.6, "roughnessFactor": 0.3,
    },
    "PlasticLogoBlue": {"baseColorFactor": [0.08, 0.28, 0.62, 1], "metallicFactor": 0.2, "roughnessFactor": 0.4},
    "WheelLogoBlue": {"baseColorFactor": [0.08, 0.28, 0.62, 1], "metallicFactor": 0.2, "roughnessFactor": 0.4},
    # ---- interior ----
    "intPlasticDkBump": {"baseColorFactor": [0.13, 0.13, 0.14, 1], "roughnessFactor": 0.7},
    "intPlasticRecycle": {  # the i3 signature recycled-plastic trim
        "baseColorMap": "/vehicles/bmwi3/art/PlasticRecycledDFS.jpg",
        "roughnessFactor": 0.65,
    },
    "intPlasticLight": {"baseColorFactor": [0.55, 0.55, 0.55, 1], "roughnessFactor": 0.5},
    "intPlasticLightBump": {"baseColorFactor": [0.48, 0.48, 0.48, 1], "roughnessFactor": 0.6},
    "intPlasticGray": {"baseColorFactor": [0.38, 0.39, 0.41, 1], "roughnessFactor": 0.5},
    "intLeatherLt": {
        "baseColorMap": "/vehicles/bmwi3/art/LeatherBMP.jpg",
        "roughnessFactor": 0.6,
    },
    "intFabric": {
        "baseColorMap": "/vehicles/bmwi3/art/FabricDFS.jpg",
        "roughnessFactor": 0.85,
    },
    "intCarpetDk": {"baseColorFactor": [0.08, 0.08, 0.08, 1], "roughnessFactor": 0.95},
    "intCarpetLt": {"baseColorFactor": [0.26, 0.26, 0.26, 1], "roughnessFactor": 0.95},
    "intAluminum": {"baseColorFactor": [0.62, 0.63, 0.65, 1], "metallicFactor": 0.9, "roughnessFactor": 0.35},
    "intSatellites": {  # speaker grilles / patterns
        "baseColorMap": "/vehicles/bmwi3/art/PatternDFS.jpg",
        "roughnessFactor": 0.7,
    },
    "intTexButtons": {
        "baseColorMap": "/vehicles/bmwi3/art/InteriorDFS.jpg",
        "roughnessFactor": 0.45,
    },
    "intTexDevices": {
        "baseColorMap": "/vehicles/bmwi3/art/InteriorDFS.jpg",
        "roughnessFactor": 0.4,
    },
    "intPlasticRed": {"baseColorFactor": [0.55, 0.08, 0.05, 1], "roughnessFactor": 0.5},
    # ---- wheels / brakes ----
    "WheelAluminumRim": {"baseColorFactor": [0.68, 0.69, 0.71, 1], "metallicFactor": 0.9, "roughnessFactor": 0.28},
    "WheelPaintDk": {"baseColorFactor": [0.07, 0.07, 0.07, 1], "metallicFactor": 0.7, "roughnessFactor": 0.35},
    "WheelTireBump": {"baseColorFactor": [0.055, 0.055, 0.055, 1], "metallicFactor": 0.0, "roughnessFactor": 0.9},
    "WheelLogo": {  # hub logo from the wheel atlas
        "baseColorMap": "/vehicles/bmwi3/art/WheelBMP.jpg",
        "metallicFactor": 0.5, "roughnessFactor": 0.3,
    },
    "WheelBrakeDisk": {  # brake disc face (wheel atlas UVs)
        "baseColorMap": "/vehicles/bmwi3/art/WheelBMP.jpg",
        "metallicFactor": 0.9, "roughnessFactor": 0.45,
    },
    "BrakeCaliper": {"baseColorFactor": [0.16, 0.16, 0.17, 1], "metallicFactor": 0.4, "roughnessFactor": 0.45},
}

GLASS = {"GlassWinds", "GlassTextured", "GlassLights", "GlassLightsDkBump",
         "GlassLightsLtBump", "GlassRed", "GlassLightsLamp", "HdLightsLens"}

out = {}
for name, stage0 in S.items():
    entry = {
        "name": name,
        "mapTo": name,                      # EXACT DAE material name - the old bug
        "class": "Material",
        "Stages": [stage0, {}, {}, {}],
        "alphaRef": 0,
        "dynamicCubemap": True,
        "materialTag0": "beamng",
        "materialTag1": "vehicle",
        "version": 1.5,                      # REQUIRED by BeamNG 0.40.5+ or the override silently fails
    }
    if name in GLASS:
        entry["translucent"] = True
        entry["translucentRecvShadows"] = True
        entry["translucentBlendOp"] = "PreMulAlpha"     # "None" renders the glass opaque (SBR4 glass uses PreMulAlpha)
        entry["castShadows"] = False
    out[name] = entry

# alias: any mesh still carrying the trimesh-era default material name
out["defaultmaterial"] = {
    "name": "defaultmaterial", "mapTo": "defaultmaterial", "class": "Material",
    "Stages": [dict(S["CarPaint"]), {}, {}, {}],
    "alphaRef": 0, "dynamicCubemap": True,
    "materialTag0": "beamng", "materialTag1": "vehicle",
    "version": 1.5,
}

with open(os.path.join(OUT, "main.materials.json"), 'w') as f:
    json.dump(out, f, indent=2)
print(f"Generated main.materials.json with {len(out)} material definitions "
      f"({len(GLASS)} translucent glass, clean mapTo names)")
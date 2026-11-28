#!/usr/bin/env python3
"""Creates art/ExteriorOST_glass.jpg: the exterior atlas with its white areas faded to near-black,
so tailgate / window trim drawn with the GlassTextured material come out dark instead of white.
Usage: make_glass_atlas.py <art_dir>   (run after export.sh has copied ExteriorOST.jpg)"""
import sys, os
import numpy as np
from PIL import Image

ART = sys.argv[1] if len(sys.argv) > 1 else "build/art"
a = np.asarray(Image.open(os.path.join(ART, "ExteriorOST.jpg")).convert("RGB")).astype(float) / 255
lum = a.mean(2, keepdims=True)
t = np.clip((lum - 0.55) / 0.25, 0, 1)      # soft edge keeps window outlines clean
out = a * (1 - t) + 0.035 * t
Image.fromarray((out * 255).astype("uint8")).save(os.path.join(ART, "ExteriorOST_glass.jpg"), quality=92)
print("wrote ExteriorOST_glass.jpg")
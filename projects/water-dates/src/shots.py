# -*- coding: utf-8 -*-
"""Source clips (Google Drive folder «Монтаж») and the chosen shots, in edit order."""
import os

SRC_DIR = os.environ.get("SRC_DIR", "/tmp/claude-0/s/233211074567/scratchpad/montazh")

# short key -> Drive file id (file saved as <id>.mp4 in SRC_DIR)
CLIPS = {
    "w_pack":   "12txg-rKR4O17zpTtWyS32K_X-GUnmF-W",  # water pack on the pavement, people take bottles
    "d_tray":   "1502Ey0hlz97DE1-X_7z9JvJSAEuTT5vE",  # dates on a tray, men take them
    "crowd":    "1Dl-sZJvGybIWzVmz4ffQ2cYptRBa2wHD",  # crowd by the gate
    "d_hands":  "1K521sT2JPMfPdea2rgXw41oJ_i9ReZ_M",  # hands taking dates
    "w_take":   "1UHD7X2j5Si2W-iJxZhF6Caznr3fC-wWK",  # people take water; minarets at the end
    "d_give":   "1cqIdGUamDKbIm8e5GzoRCjhShruNCukm",  # dates handed out, courtyard
    "d_beige":  "1dqP153vguZ2ctF1y6Ku1CPeTDEVnEMN7",  # dates, woman in beige (not used)
    "w_place":  "1euYT9VtW4RWoAQw0ewfu81TKWxJKED_K",  # water packs placed, walk to the minarets
    "gate":     "1gARSBQm9mU2yLD8O44DRjayTEXAfFiEe",  # crowd at the gate (not used)
    "w_boy":    "1nJkuVzXFQr8OEOe2B5nmdq3f1yzomENm",  # boy takes water
    "d_niqab":  "1wT1LJBPBlNt1zFobRndPSO5f2FDQzbwF",  # dates at the gate, women in niqab
}


def src_path(key):
    return f"{SRC_DIR}/{CLIPS[key]}.mp4"


# (shot name, clip, in, out) in edit order
SHOTS = [
    ("s01_place",  "w_place", 0.0, 2.3),
    ("s02_pack",   "w_pack",  0.0, 3.6),
    ("s03_bottle", "w_pack",  3.8, 6.2),
    ("s04_take",   "w_take",  2.2, 5.8),
    ("s05_boy",    "w_boy",   0.0, 3.2),
    ("s05b_carry", "w_boy",   3.4, 7.4),
    ("s06_tray",   "d_tray",  0.0, 4.4),
    ("s07_give",   "d_give",  0.3, 4.7),
    ("s08_hands",  "d_hands", 1.0, 5.2),
    ("s10_walk",   "w_place", 2.4, 5.6),
    ("s12_left",   "w_place", 5.8, 7.8),
    ("s13_crowd",  "crowd",   0.0, 8.6),
]
# dropped: crowd at the gate and the wide minaret shot: too many women's faces the detector missed

# face tracks to blur (women), per shot: filled in after reviewing build/faces/review_<shot>.jpg
# s11: blur every face track except clear men and lamp false-positives
_S11_KEEP = {0, 1, 2, 3, 4, 7, 9, 11, 17, 25, 29, 34, 42, 56, 66, 68}
BLUR = {
    "s07_give": [18, 19, 24, 25],
    "s13_crowd": [3, 5, 16, 20, 25, 26, 35, 36],
    "s09_gate": [7, 8],
    "s10_walk": [25],
    "s11_wide": "all_except", 
}
BLUR_KEEP = {"s11_wide": _S11_KEEP}

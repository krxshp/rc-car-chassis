# Morning Confirmation Questions

The v4 bottom chassis (`cad/redesign/params.py`) is fully parametric, so once you confirm these exact component specs, we can update any dimension and re-export the STEP/STL files in seconds:

1. **Battery pack & holder:** Are you using a single bare 18650 cell (`Ø18 × 65 mm`) with a plastic spring holder (adds ~5–8 mm to length), a 2S LiPo pack, or something else? Please share the exact `L × W × H` (or `Ø × L`) including any holder/leads.
2. **Converter, ESC, and receiver:** What are the exact board dimensions (`L × W × H`) and models for the converter (`converter.ipt`), motor driver/ESC, and RC receiver/microcontroller you need to fit in the mid-chassis bay?
3. **Final motor choice:** Are you sticking with the **370 brushed DC motor** (`Ø24.4 × 30.8 mm`, `2 mm` shaft) or planning to switch back to the **1404 brushless motor**?
4. **Wheels & hubs:** What is the exact outer diameter, tire width, and hub/hex style (e.g., `Ø42 mm` vs `Ø50 mm`, `3 mm` direct-press vs `7 mm` or `12 mm` hex) of the wheels you're using?
5. **Rear axle hardware:** Do you have `3 mm` steel rod + `MR63ZZ / 683ZZ` (`3×7×3 mm`) bearings on hand, or should the rear bosses be sized for a different bearing/bushing OD (or direct printed bore)?
6. **Steering servo & front linkage:** Are you reusing the **MG90S / SG90** servo with your existing `swingarmv1` and `topsteeringv1` parts, and is laying the servo low/flat okay for your steering horn geometry?
7. **Body shell attachment:** Do you want the shell to bolt on using the original front/rear M3 screw holes (`X = 4.3 / 154.9 mm`), snap on/off with `5×2 mm` neodymium magnets along the side bosses, or use vertical body posts with R-clips?

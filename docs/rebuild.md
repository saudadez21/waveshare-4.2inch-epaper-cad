# Rebuilding the model

Run the commands from the repository root.

## Export the assembly

Use KiCad 10 with its standard footprint and 3D model libraries. These commands
overwrite the STEP and GLB files in [exports](../exports/).

```sh
kicad-cli pcb export step -f --drill-origin -o exports/EPD-4in2-Rev2.2.step kicad/EPD-4in2-Rev2.2.kicad_pcb
kicad-cli pcb export glb -f --drill-origin --include-tracks --include-zones --include-pads --include-silkscreen --include-soldermask --cut-vias-in-body --no-extra-pad-thickness -o exports/EPD-4in2-Rev2.2.glb kicad/EPD-4in2-Rev2.2.kicad_pcb
```

## Regenerate a part

Use Python 3.13 to rebuild the display and flex cable.

```sh
python -m pip install cadquery-ocp-novtk==8.0.1.1.0
python scripts/display.py
```

For the PH connector (P2), run `python scripts/ph_header.py` instead.
Both scripts save STEP files in [Module.3dshapes](../kicad/Module.3dshapes/).
[Export the assembly](#export-the-assembly) again to include your changes.

- The flex cable ends at the J3 opening. If you move J3 or the PCB slot,
  update `J3_X`, `J3_Y` or `BEND_Y` in [display.py](../scripts/display.py).
  Set `BOARD` to the PCB thickness.
- If you resize the display, update the [DS1 footprint](../kicad/Module.pretty/EPD-4in2-V2.kicad_mod)
  and its copy on the PCB.

# Waveshare 4.2-inch e-Paper Module CAD Model

An unofficial CAD model of the Waveshare 4.2-inch monochrome e-Paper Module (V2)
for enclosure design and mechanical integration.

[STEP for CAD](exports/EPD-4in2-Rev2.2.step) /
[GLB for 3D viewers](exports/EPD-4in2-Rev2.2.glb) /
[KiCad source](kicad/) /
[Rebuild guide](docs/rebuild.md)

| Display side                                     | Connector side                                 |
| ------------------------------------------------ | ---------------------------------------------- |
| ![Display and lower flex fold](docs/display.png) | ![Driver board and FPC socket](docs/board.png) |

## Enclosure dimensions

To align the enclosure window with the active area, offset it
**3.60 mm upward** from the PCB center.

| Feature                    | Model dimensions (mm)                  |
| -------------------------- | -------------------------------------- |
| PCB outline                | 103 x 78.5                             |
| Mounting holes             | 97 x 72.5 center spacing, 3.0 diameter |
| Display panel              | 91 x 77 x 1.20                         |
| Viewing area               | 85.8 x 64.5                            |
| Active area (400 x 300 px) | 84.8 x 63.6                            |
| Assembly thickness         | 8.82 including the rear connector      |

These dimensions describe the CAD model. Check critical clearances on your
module before making an enclosure.

## Editing in KiCad

Open the [PCB](kicad/EPD-4in2-Rev2.2.kicad_pcb) in KiCad 10 with the standard 3D libraries installed.
Press Alt+3 to view the assembly.

The routing and layer stack are approximate. **Do not use this PCB for fabrication.**

## References

- Waveshare [product photos and dimensions](https://www.waveshare.com/4.2inch-e-Paper-Module.htm),
  [V2 mechanical drawing](https://files.waveshare.com/upload/9/97/4.2-inch-e-Paper-V2-user-manual.pdf#page=7)
  and [schematic and board layout](https://files.waveshare.com/upload/9/97/4.2inch_e-Paper_Schematic.pdf).
- JST [PH series connector dimensions](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf).
- [KiCad library licensing](https://www.kicad.org/libraries/license/).

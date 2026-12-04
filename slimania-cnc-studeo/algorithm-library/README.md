# Slimania CNC — Algorithm Library

A standalone Python tool for generating original geometric CNC ornaments and exporting them as DXF files.

## Windows quick start

1. Install Python 3.10 or newer and enable **Add Python to PATH**.
2. Double-click `run.bat`.
3. Choose a pattern family and enter the panel dimensions in millimetres.
4. Find the DXF in the `output` folder and open it in Aspire.

The generator creates new geometry from mathematical rules; it does not trace or claim ownership of third-party artwork. Review each DXF in Aspire and simulate toolpaths before cutting.

## Included starter patterns

- 8-fold rosette
- 10-fold rosette
- 12-fold rosette

This is the first starter pack. New independent algorithms can be added as separate Python modules without changing the existing DoorCNC editor or the `slimania-maroc` store.

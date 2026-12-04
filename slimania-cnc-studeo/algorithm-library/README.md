# Slimania CNC - Prompt to DXF

A standalone generator for original geometric CNC ornament studies. Each run exports one DXF and one separate black-and-white SVG preview.

## Windows quick start
1. Install Python 3.10+ once and enable Add Python to PATH.
2. Double-click run.bat.
3. Type a short design prompt.
4. Enter width, height and safety margin in millimetres.
5. Open the DXF from output in Aspire. Open the matching SVG for its separate preview.

No pip install, internet connection, ezdxf, or other third-party package is needed.

## Prompt examples
- porte slimania rosette 12-point 1000x2000
- star lattice 8-point
- flower 10-point grid repeat
- زخرفة سليمانية 12 نجمة
- زهرة هندسية 8 نقاط

Recognised prompt hints:
- Point count: 8, 10, 12, or 16.
- Family: rosette (default), lattice / شبكة / مشبك, or flower / زهرة.
- Layout: grid / repeat / تكرار makes a repeated panel; otherwise a central composition with four corner medallions is made.

## Files
- generate.py: prompt parser and R12 DXF writer.
- run.bat: Windows launcher.
- requirements.txt: documents that no extra packages are needed.
- output: generated DXF files and separate SVG previews.

## Important
This is a prompt-assisted rule-based generator, not a general AI that understands every free-form request. It recognises the keywords listed above; unknown wording falls back to a rosette. Inspect vectors in Aspire, check dimensions and contours, and simulate toolpaths before cutting. The designs are procedural constructions, not claims of historical authenticity or exclusive ownership.

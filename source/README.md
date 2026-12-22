# Rebuild the CAD and printable parts

[Project overview](../README.md) · [Assembly guide](../docs/assembly.md) · [Check results](../validation)

The D1.7 brackets and J0.1 forming tools share a single set of dimensions. The scripts use Python 3.12, CadQuery 2.8.0 and NumPy 2.5.4. To print the existing parts, use the [STL files](../print) directly.

## Run from the repository root

On Windows with the Python launcher installed, use PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r source\requirements.txt
.\.venv\Scripts\python.exe source\rebuild.py
```

On Linux or macOS with Python 3.12 installed, use a terminal.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r source/requirements.txt
.venv/bin/python source/rebuild.py
```

The [build script](rebuild.py) runs the generators in order with assertions enabled. It writes to the ignored `build/` directory and stops on the first failed check. Use a fresh build directory when changing part names, as old outputs remain in place.

| Generated directory under `build/` | Contents | Published parts |
| --- | --- | --- |
| `DB23-D1.7/CAD` | Brackets, gauges, samples and reference assembly | [Bracket STEP](../cad/bracket) |
| `DB23-D1.7/Print` | Parts 00 to 06, oriented for printing | [Bracket STL](../print/bracket) |
| `DB23-D1.7-Jig-J0.1/CAD` | Six forming tools | [Press STEP](../cad/press) |
| `DB23-D1.7-Jig-J0.1/Print` | A1 to A3 and B1 to B3 | [Press STL](../print/press) |
| `DB23-D1.7-Jig-J0.1/Trial-plate` | `DB23-J0.1-Lower-Trial.stl` | [A1 and A2 together](../print/press/A1-A2-Lower-Trial.stl) |

The two output roots also contain JSON reports. The combined trial plate is copied to the build root for convenience. Slicer measurements, rendered illustrations, documentation and the download archive are separate published records.

## Coordinates and parameters

All dimensions are in millimetres. X runs along the connector, Y runs rearwards from the front face of the flange and Z runs upwards from the top of the motherboard. The assembly instructions measure from the **back** of the flange. Subtract the modelled 0.65 mm flange thickness from CAD Y coordinates to compare them.

| Feature | CAD coordinate | Distance from flange back |
| --- | --- | --- |
| Lower 11 tails | Y 8.08 | 7.43 |
| Upper 12 tails | Y 10.92 | 10.27 |
| Board mounting axes | X ±22.135, Y 9.50 | 8.85 |

The [reference assembly](../cad/bracket/Reference-01-cups-and-wires.step) contains the rear-nut bracket, 23 cutaway cups, 23 formed wires and two example flange rims. It illustrates mechanical fit. Check contact numbering on the actual connector.

## Source map

- [direct.py](direct.py) defines the bracket, cup entries, wire paths and gauges. [verify.py](verify.py) checks the parts and builds the reference assembly.
- [trial.py](trial.py) extracts the drill sample from the full bracket. [motion.py](motion.py) calculates the wire paths through the bends.
- [press.py](press.py) builds the trial and full tools. [check_press.py](check_press.py) checks their fit and movement. [plate.py](plate.py) combines the two lower trial parts in a single STL.

If you alter a dimension, rebuild both sets together. Inspect the new slice and repeat the physical fit checks with the actual connector, fasteners and wire.

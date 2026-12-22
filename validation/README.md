# Geometry and print checks

[Project overview](../README.md) · [Build instructions](../source) · [Assembly guide](../docs/assembly.md)

The checks cover the D1.7 brackets, gauges and samples and the J0.1 forming tools. A clean rebuild reproduced all 14 published STL files byte for byte. The 14 STEP files were checked for equivalent geometry. STEP metadata and entity ordering can change between exports.

| Check | Bracket and gauges | Hand press |
| --- | --- | --- |
| STEP solids and STL meshes | [7 parts](bracket/Mesh-checks.json) | [6 tools](press/Mesh-checks.json) |
| Fit at nominal dimensions | [64 interference checks](bracket/Fit-checks.json) | [56 interference checks](press/Fit-checks.json) |
| Movement | [581 lower and 361 upper wire positions](bracket/Motion-checks.json) | [221 positions during the lower return](press/Fit-checks.json) |
| Reference slices | [0.08 mm layers](bracket/Slice-checks.json) | [0.12 mm layers](press/Slice-checks.json) |

The combined A1 and A2 plate contains two independent solids by design. The separate reference STEP contains 49 solids. Neither is a single printable component.

## Reading the results

The fit checks include deliberate clashes to confirm that unsuitable geometry is detected. A 39 mm rectangular rear housing fouls the tapered opening. A lower wire bent through 145° without the matching 55° return hits the support at all 11 positions on both brackets. These checks explain why the socket gauge and the bending sequence matter.

The numerical model assumes Ø0.60 mm round wire, 1.00 mm centreline bend radii and solder confined to the cups. The lower path has a nominal 0.30 mm gap to the ramp and 0.32 mm clearance on each side of the guide. The press touches the wire at its working faces. These dimensions exclude printing error, solder build-up and wire springback.

## Physical checks

Use [gauge 04](../print/bracket/04-Socket-fit-gauge.stl) for the shell and test the selected fixings on [00](../print/bracket/00-Test-end.stl) or [05](../print/bracket/05-Insert-test.stl). Slight rear-wall deflection was observed with a brass insert. Check the cooled print before fitting a connector.

The calculations cannot establish forming force, solder-joint strength, heat resistance or electrical performance. Check the released tails with gauge 03 and test each contact with a meter before installation. A complete wired motherboard trial remains unconfirmed.

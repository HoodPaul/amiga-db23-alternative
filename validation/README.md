# Geometry and print checks

[Project overview](../README.md) · [Build instructions](../source) · [Assembly guide](../docs/assembly.md)

The checks cover the D1.8 brackets, gauges and samples and the J0.2 forming tools. The printable files were checked against the D1.8 build. The [solid comparison with D1.7](D1.7-comparison.json) shows no change to the wire guides or simulated paths. The A2 and B2 keeper STLs are byte-for-byte identical to J0.1.

| Check | Bracket and gauges | Hand press |
| --- | --- | --- |
| STEP solids and STL meshes | [7 parts](bracket/Mesh-checks.json) | [6 tools](press/Mesh-checks.json) |
| Fit at nominal dimensions | [64 interference checks](bracket/Fit-checks.json) | [56 interference checks](press/Fit-checks.json) |
| Movement | [581 lower and 361 upper wire positions](bracket/Motion-checks.json) | [221 positions during the lower return](press/Fit-checks.json) |
| Reference slices | [0.08 mm layers](bracket/Slice-checks.json) | [0.12 mm layers](press/Slice-checks.json) |

The combined A1 and A2 plate contains two independent solids by design. The reference STEP contains 49 solids and is for inspection only. The reference slices cover both full brackets, both test ends, the six press parts and the combined trial plate. The unchanged gauges and drill sample retain their original geometry.

## Reading the results

The fit checks include deliberate clashes to confirm that unsuitable geometry is detected. A 39 mm rectangular rear housing fouls the tapered opening. A lower wire bent through 145° without the matching 55° return hits the support at all 11 positions on both brackets. These checks explain why the socket gauge and the bending sequence matter.

The numerical model assumes Ø0.60 mm round wire, 1.00 mm centreline bend radii and solder confined to the cups. The lower path has a nominal 0.30 mm gap to the ramp and 0.32 mm clearance on each side of the guide. The press touches the wire at its working faces. These dimensions exclude printing error, solder build-up and wire springback.

## Rear extension and board clearance

Both mounting feet extend 1.00 mm further back. The solid comparison confirms that the only material removed from the original brackets was the extra 2.00 mm of depth in the blind insert holes. Both pilot holes remain Ø4.00 mm and leave 3.60 mm of plastic at the closed end.

The original D1.7 model reserved a continuous 0.80 mm high strip beginning 12.61 mm from the **front** of the flange. The new feet extend 0.99 mm into this conservative zone at each end. The fit reports record the overlap separately under the legacy filter zone entries. The central area between the feet remains clear. The strip represents an assumption about possible filter positions. Actual clearance depends on the board.

## Physical checks

Use [gauge 04](../print/bracket/04-Socket-fit-gauge.stl) for the shell and test the selected fixings on [00](../print/bracket/00-Test-end.stl) or [05](../print/bracket/05-Insert-test.stl). The deeper insert holes allow space for displaced plastic. Check the wall and screw engagement after cooling. Verify clearance under both feet before soldering.

The calculations cannot establish forming force, solder-joint strength, heat resistance or electrical performance. Check the released tails with gauge 03 and test each contact with a meter before installation. A complete wired motherboard trial remains unconfirmed.

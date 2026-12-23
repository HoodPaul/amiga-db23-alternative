# Amiga DB23 Alternative

Build a right-angle Amiga video or external floppy connector from a solder-cup DB23, a one-piece printed bracket and 23 lengths of solid wire. Each wire runs directly from its solder cup to the original motherboard footprint. No adaptor PCB is required.

**[Download the printable STLs](https://github.com/HoodPaul/amiga-db23-alternative/raw/refs/heads/main/downloads/Amiga-DB23-Alternative-STL.zip)** · **[Illustrated assembly guide (PDF)](docs/Amiga-DB23-Alternative.pdf)** · [Parts and assembly](docs/assembly.md) · [STEP files](cad) · [Rebuild from source](source)

<p align="center">
  <img src="docs/images/connector.png" width="48%" alt="Front view of a female DB23 in the one-piece bracket">
  <img src="docs/images/formed-wires.png" width="48%" alt="Rear view showing the 11 lower wire tails in teal and the 12 upper wire tails in gold">
</p>

Use a **male DB23 for video** or a **female DB23 for the external floppy drive**. Both use the same bracket design. Check the shell, pin numbering and mounting footprint against your own board before assembly.

## Start with the socket gauge

Print [04 · Socket fit gauge](print/bracket/04-Socket-fit-gauge.stl) first. It takes about seven minutes and 0.71 g of PETG on the reference profile. Slide it over the bare solder cups with the two V-notches towards the motherboard and the circular recesses towards the metal flange. The flange should sit flush by hand.

Choose **one** mounting option. Both D1.8 brackets have a flat roof, individual solder-cup guides and two captive nuts for the front jackposts.

| Motherboard fixing | Test one end | Full bracket | Estimated print |
| --- | --- | --- | --- |
| Rear-loading M3 nuts | [00 · Nut test](print/bracket/00-Test-end.stl) | [01 · Rear nuts](print/bracket/01-One-piece-rear-nuts.stl) | 49 min, 4.80 g |
| M3 brass inserts fitted from below | [05 · Insert test](print/bracket/05-Insert-test.stl) | [02 · Inserts](print/bracket/02-One-piece-inserts.stl) | 49 min, 4.94 g |

### D1.8 fit and tool compatibility

Both brackets extend **12.95 mm behind the flange**, 1.00 mm further than D1.7. Check that the extra depth clears the filter components behind both mounting feet. The 23 wire routes, front fixings and motherboard hole centres are unchanged.

The insert version has **1.80 mm of plastic behind each Ø4.60 mm insert** and **8.90 mm deep pilot holes**. The extra depth leaves room for displaced plastic. Keep the inserts just below the board-facing surface.

If you use the hand press, pair D1.8 with **J0.2 jaws**. The earlier jaws stop 1 mm early. The original A2 and B2 keepers and parts 03, 04 and 06 can be reused.

<details>
<summary>View the extra material, highlighted in green</summary>

![Rear view showing the extra millimetre across the back and both mounting feet](docs/images/rear-extension.png)

</details>

## Print and assemble

1. Print in the supplied orientation at **100% scale**. The reference Bambu A1 profile uses PETG, a 0.4 mm nozzle, four walls, 15% infill and no supports. Use **0.08 mm layers** for the bracket and gauges and **0.12 mm** for the hand press.
2. Try the bare connector and fixings. Solder the wires into the cups away from the plastic. Let them cool and feed them straight through the individual guides.
3. Form the **11 lower wires first**. The [double bend](docs/images/lower-bend.gif) clears the filled cups and brings the tails back towards the flange. Then turn the **12 upper wires** down through 90°. The [J0.2 hand press](print/press) is optional.
4. Check the tails with [03 · Tail gauge](print/bracket/03-Tail-gauge.stl). Remove the gauge, then check all 23 connections and test for shorts before fitting the assembly to the unpowered board.

Read the [illustrated guide](docs/Amiga-DB23-Alternative.pdf) before bending. A 145° lower bend made without the return will drive the wire into the printed support.

## Verification

The D1.8 brackets and J0.2 tools have been checked in CAD and sliced for printing. The wire guides retain the D1.7 geometry printed on two different printer brands. The revised insert fit, board clearance and electrical operation still need physical confirmation. See the [check results and limitations](validation).

## Credits

Paul of UK Computing Limited and Jon of JMC Electronics, with AI assistance through Codex.

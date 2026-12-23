# Parts and assembly

[Project overview](../README.md) · [Illustrated PDF](Amiga-DB23-Alternative.pdf) · [Printable parts](../print) · [STEP models](../cad)

The D1.8 bracket supports a solder-cup DB23 at the edge of the motherboard. The flat roof faces upwards when installed and lies on the print bed during printing. The connector is shown with the 12-contact row uppermost when installed.

## Parts for one port

| Quantity | Item | Selection and fit |
| --- | --- | --- |
| 1 | DB23 with solder cups | Male for video, female for external floppy. Use the original port to confirm orientation. |
| 1 | Printed bracket | [01](../print/bracket/01-One-piece-rear-nuts.stl) for rear nuts or [02](../print/bracket/02-One-piece-inserts.stl) for heat-set inserts |
| 23 | Straight solid wires | Modelled at Ø0.60 mm. Leave excess for the cup, bending, handling and trimming. |
| 2 | Front jackposts | M3 rear studs reaching 5.1 to 5.4 mm from the front face of the flange. Check the cable-side thread separately. |
| 2 | Front M3 nuts | 5.50 mm across flats, 2.40 mm thick. Slide them in from the centre with the flats vertical. |
| 2 | Board screws and insulating washers | Low-profile heads. Suggested lengths below assume a 1.60 mm board and 0.50 mm washers. |
| 1 | Insulated wire for the shell | Preserve the connection to the original shield pad after identifying it on the board. |

### Motherboard fixings

- **01 · Rear nuts.** Fit two further M3 nuts through the rear slots. Try M3 × 12 mm screws from underneath. A nut corner may project by about 0.08 mm. Leave the shallow printed steps in the screw bores intact.
- **02 · Brass inserts.** The design assumes M3 inserts measuring Ø4.60 × 5.70 mm, blind pilots Ø4.00 × 8.90 mm and M3 × 8 mm screws. Fit the inserts from below, slightly below the board-facing surface, with the socket removed and the bracket off the board. The nominal rear wall is 1.80 mm thick behind the insert. A flush insert leaves 3.20 mm for displaced plastic. Check a cooled [05 test end](../print/bracket/05-Insert-test.stl) for swelling, splits and loss of clearance.

With the stated washer and board thickness, an M3 × 8 mm screw enters the insert by 5.90 mm, leaving 3.00 mm to the end of the empty pilot. Fit the insert to its normal seating depth. Allow it to cool and check the screw with a spacer representing the board and washer. Stop if the screw bottoms out before clamping. Confirm clearance beneath the motherboard. Insulate the full area under the screw heads.

## Board clearance

Both D1.8 brackets measure 12.95 mm from the back of the flange to the rear face. The extra 1.00 mm is shown in green below. Check both feet against nearby components, solder and pads. The printed shell gauge checks the connector only.

<p align="center"><img src="images/rear-extension.png" width="65%" alt="The added material is confined to the rear face and ends of the bracket"></p>

## 1. Check the bare connector

<p align="center"><img src="images/socket-gauge.png" width="72%" alt="Socket gauge with the two V-notches on its lower edge and the two circular flange recesses facing the viewer"></p>

Print [04](../print/bracket/04-Socket-fit-gauge.stl) flat with the round recesses upwards. Slide the gauge over the cups, recesses facing the flange and notches towards the board. Both mounting holes should align and the flange should sit flush without screw pressure. Remove the gauge.

The opening widens from 35.60 mm at the board to 39.60 mm at the roof over 11.50 mm. A rectangular rear shell can foul the narrow edge. The two Ø5.20 × 0.50 mm recesses accommodate the raised metal around the flange holes. Check the rim height on your connector.

Test the right end of the connector as seen from the mating face with 12 contacts uppermost. Use [00](../print/bracket/00-Test-end.stl) or [05](../print/bracket/05-Insert-test.stl) to check the nuts, cup seating and two wires in each row. These features are outside the scope of gauge 04.

## 2. Print and inspect

<p align="center"><img src="images/print-orientation.png" width="70%" alt="Full bracket in print orientation with the flat roof on the build plate"></p>

Print the supplied STLs in millimetres at 100% with no mirroring. The reference profile uses PETG, a 0.4 mm nozzle, four walls, 15% infill and no supports. Use 0.08 mm layers for parts 00 to 06 and 0.12 mm for the optional forming tools. Inspect the dividers, cup entrances and nut slots before assembly.

**Only clear an obstructed hole.** Try the [seven-hole sample 06](../print/bracket/06-Drill-sample.stl) first. With the socket removed, mark a 2.00 mm drill bit 3.00 mm from its very tip. Turn it by hand in a pin vice, square to the lead-in. Stop as soon as the obstruction clears. Keep the mark outside the recessed face carrying the holes. The bore narrows to the wire guide at 3.50 mm. **Do not drill through.** Remove all swarf and try the bare socket again.

## 3. Solder the wires straight

Measure from the **back of the metal flange**. The reference connector body ends at 5.00 mm and the cups reach 8.50 mm. The model assumes Ø1.80 mm cups with a Ø1.20 mm bore. Check actual wire and cup fit on a spare contact.

Solder straight wires into the cups with the connector away from the print. Keep solder inside each cup so the exposed wire can bend freely. Let the joints cool before threading the wires. Fit the front nuts, feed each wire through its own guide and seat the flange by hand.

## 4. Form the lower 11, then the upper 12

Work off the board. Support the flange and end blocks. Use a narrow tool near the bend and keep the load off the joint and dividers. Try the sequence on a spare wire first.

| Row | Start of bend from flange back | Wire shape at a 1.00 mm centreline radius | Board hole from flange back |
| --- | --- | --- | --- |
| Lower 11 | 8.90 mm | 145° turn with a 55° return | 7.43 mm |
| Upper 12 | 9.27 mm | Single 90° turn | 10.27 mm |

<p align="center"><img src="images/lower-bend.gif" width="72%" alt="Lower wire turns 90 degrees beyond the cup and then moves back towards the flange with a matching reverse bend"></p>

1. Mark the start of the return 4.90 mm along the straight lower wire from the cup tip. Start the first turn 0.40 mm beyond the cup.
2. Turn the wire down through 90°. Keep the tail vertical as you increase both bends together, passing through 120° and 30° before reaching 145° and 55°. **Making the 145° bend alone will hit the support.**
3. Inspect all 11 lower joints before bending the 12 upper leads. Stop if a joint moves, a divider flexes or a lead resists.

### Optional J0.2 hand press

<p align="center"><img src="images/press-set.png" width="65%" alt="Lower press in teal, removable keeper in orange and upper press in blue"></p>

Use J0.2 jaws with D1.8. The J0.1 jaws would stop 1.00 mm early. Keepers A2 and B2 remain interchangeable.

Use the [trial tools](../print/press) on 00 or 05 first. The [A1 and A2 plate](../print/press/A1-A2-Lower-Trial.stl) contains the same two pieces as the individual files. A3 tests the upper row. For a complete bracket use B1, B2 and B3.

- Work roof down with the rear facing you. Rest the fence against the outside of the right pillar. Leave at least 5 mm of free tail beyond the bracket during the trial.
- After the initial 90° bends, bring B1 up to the lower leads. Fit keeper B2 from the flange side. Move the two faces together with light finger pressure. The complete return moves the tails 2.47 mm towards the flange. Stop when the pads meet the pillars.
- Slide B2 towards the flange to clear the pegs, lift it away, then withdraw B1 to the rear. Check for springback.
- Pre-bend the upper leads individually to nearly 90°. Guide B3 into the slots without the keeper, ease it up to the stops and withdraw it straight back. Never force the tools with a vice or clamp.

## 5. Verify before installation

1. Try [03 · Tail gauge](../print/bracket/03-Tail-gauge.stl) with the V-notches facing the flange. All tails should enter together without force. Remove the gauge.
2. Identify contact 1 for the actual connector. Views from the mating face and solder side are reversed. Off the board, check continuity to each intended tail and test for shorts between contacts and to the shell.
3. With the Amiga disconnected from power, check the board footprint. The mounting centres are 44.27 mm apart. Contact pitch is 2.77 mm, with 2.84 mm between rows and a 1.385 mm stagger.
4. Check that the base sits flat and the metalwork clears the case and nearby components. Secure the bracket, solder the tails, trim them and inspect the joints. Bond the shell to the verified original shield pad with insulated wire.
5. Remove clippings and recheck connections against the board schematic before applying power. Account for intentional ground connections on the board.

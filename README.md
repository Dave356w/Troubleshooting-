# Safety Circuit Trainer (prototype)

Where this is heading: [docs/FRAMEWORK.md](docs/FRAMEWORK.md) describes the plan for an equipment-specific troubleshooting companion built on these schematics.

An interactive safety-circuit troubleshooting exercise. Pick the elevator from the chip in the header or in the
start dialog:

| Elevator | Controller | Print | Supply |
|---|---|---|---|
| 400A | Miconic TX | S44100160 | 110 VAC (ASIB_110) |
| 3300 | LDU | S41326406 | 36 VDC (USK) |
| 330A | Miconic HX | S44100156 | 120 VAC (110V-CRIP) |
| MPH II | MPH II hydro | 7265C30 | 115 VAC (ACH) |

Open the GitHub Pages site, or download the offline build (see Files).

## What's modelled

### 400A
- One complete safety-chain path, traced from the print across sheets 5, 7, 8 and 15.
- Sheet 5: TC transformer → SI-10 → ASIB_110.
- Sheet 8: pit string (ISKD1/2) → RB1/RB2 detour to the ACUM trip contacts on sheet 15 → car-top string → X2-1-2:1 (ISKD3) → overtravel, machine stop, governor and JHM → door relay contacts (ISKD4/5).
- Sheet 7: the SDOOR/CDOOR relay coil circuits (stop switches, gate contacts, hoistway locks), so a gate fault on sheet 7 shows up as an open contact on sheet 8.
- The controller's ISKD1–5 input lamps are shown lit or dark from the start, as they would be on the equipment.
- Sixteen exercises: the car-top contacts and ACUM trip contacts (called as sections), front and rear car gates, trail conductors X6:2 (high resistance), X6:3 and X6:5, the governor and its field wire, JHC1, STOP/JHM, fuse SI-10, wire RB1, the X7:2 lock-string return, and open SDOOR and CDOOR relay coils.

### 3300
- The safety chain from the LDU step-up supply USK through sheets 13 (safety circuit p1) and 15 (p3, KTMB & KSS), returning to 0V at SKC 10/18 on sheet 8.
- Pit, car-top, machine-space and governor contacts, the JHM tool stop, KNE limits, the car door (KTC) and landing door locks (KTS) for three landings, then KNA and the hoistway door contacts back to ISK on WDPNA.
- The LDU's ESM display is shown as on the equipment: the four asterisks on its top row are the taps IUSK (start), ISPT (inspection/access), RTS (tap ikts, car and shaft doors) and ISK (hoistway, end of chain), with `_` for a dead tap (3300 service training slides 78–81).
- The meter is DC and signed: with the red probe on the lower-voltage side the reading is negative, and the app warns you.
- Sixteen exercises: the car-top loop (JREC, KSR, JRH), trail cable conductors SKC 2/18, 3/18 and 12/18, the car door KTC, landing doors KTS-1, KTS-2 and KTS-n (high resistance), KBV, KF, KNA, JHC1, the JHM tool stop (high resistance) and the RUM relay on the CANCNA (SET coil open; called as the RUM/RUM1 section).
- Configuration assumed (shown in "Model notes"): not NYC, KTMB & KSS, single access side (2JHC and NXSDI jumpered), KCBS jumpered, KLSG fitted, three landings. 36 VDC is taken from the field markup "36 VDC on KSS".

### 330A
- The HX-NI normal-service safety circuit and door-relay circuits use sheets 5 (TDC power supply), 7 (door locks), and 8 (safety circuit). The complete S44100156 print set is available in the sheet picker.
- Six CRIPHNA LEDs (SKD1–SKD6) show the phase monitor, pit string, car stops, hoistway locks, car gates, and motor overload/thermostat sections. The simulator uses a 120 VAC supply and the print labels the fused rail 110V-CRIP.
- Sixteen exercises cover the door-power switch and SI3 fuse, phase monitor, pit stop and pit door, in-car stop, KNA, the car-top stop and car inspection sections, the machine-room inspection switch, front hoistway lock string, SH-OL overload, motor thermostat, a high-resistance front gate contact, a high-resistance stop in the door-coil feed, and an open SDOOR relay coil. The guided pit exercise lets you call the section you can isolate at CRIP X17.1 and X17.2.
- Error codes (field-verified): error 106 (phase monitor) is logged whenever SKD1 is lost on the CRIP, so an open SI3 or door-power switch logs 106 too. Error 110 (motor overload) is logged when the SH overload trips or the motor thermostat detects an overheated motor. Error 108 (over temp hyd) is the oil thermistor, a separate sensor. Reference mode shows 106 when SKD1 is the first dark LED and 110 when SKD6 is.
- The exercise assumes TDC power, a three-phase wye-delta starter, front doors only, and the optional JHC2 and rear fixed stop contacts shown fitted. The Miconic HX manual and 330A Hydro I/O Simulation were used to cross-check the indication sequence.

### MPH II
- The front-door safety circuit from print 7265C30: column 4 (T1, the 5VPS switch and the ACSC fuse to ACH and ACC on TP1), column 6 (stop string, front hoistway locks, front gate, LKF/GTF relays and the 29/40/40A coils) and column 8 (the MHC inputs). The other 47 sheets are in the sheet picker.
- Five lamps: the MHC inputs K29 (DS19), K40 (DS25) and K40A (DS17), and RMH-DS1 and RMH-DS2, which show that the 29 and 40A coils have supply. Because the K lamps are switched by relay contacts, an open 29 coil leaves RMH-DS1 lit and K29 dark.
- Sixteen exercises:
  - Stop string: the ACSC fuse, jumper J2 missing, pit stop, car-top station stop, car-top pendant stop, emergency exit, AUX STOP, a high-resistance car station STOP, and an open 29 relay coil.
  - Door circuits: the front bottom and top locks, the TT-9 lock return wire, high-resistance intermediate locks, the front gate, the TC1-2 traveling-cable conductor, and an open 40 relay coil (K40 dark while K40A and RMH-DS2 stay lit).
  - The two car-top stops share TMS-9 and TMS-10, so for those you call the car-top stop section.
- The exercise assumes front doors only, bypass switches in NORMAL, access switches off, the car in AUTO and jumper J2 fitted. The MPH-2 service manual and the MPH I & II hand-held tool manual were used for the LED meanings and RMH board devices.

### Device descriptions
Hover over a device name or acronym on the print, or tap it on a touch screen, to see what it is.
- Names that have a description are shown in dark blue on the print. Pin, tap and symbol marks keep their print colour.
- A hint bubble at the start of each exercise explains this; **Don't show again** turns it off on that device.
- **3300:** 288 terms, matched at about 2,000 places on the sheets. Descriptions come from the print legend in the marked-up set (S44100404–417, legend pages 20–22). The CO NX 300-NA diagnostics manual (EJ 41323905) adds board connectors, switches and safety-circuit taps. The commissioning manual (EJ 41323903) and the 3300 service training slides add the WDPNA connector groupings and the tap descriptions.
- **400A:** 261 terms. On the exercise sheets (5, 7, 8 and 15) the bubbles cover the supply and fuses (TC, SI-10, ASIB_110 and its return), the stop, gate and lock contacts, and terminals. They also separate each door relay's coil (13–14, 120 VAC) from its 3–4 safety-chain contact and from its 1–2 contact, which switches the 24 VDC ASILOG input.
  - The legend on sheets 37–40, read by OCR and checked by hand.
  - The 400A sequence-of-operation deck: boards, ASIBNA LEDs and relays, brake contactors and the trip-preparation steps.
  - The Quick Books: SKD lamp meanings (52-QB5), and SMLCD errors 72–76 (Safety110V … SafetyEnd), one for each ISKD section (52-QB4).
  - The 400A print is a scan, so labels were found by OCR and some device names on the sheets are missed.
  - Safety devices that the 400A legend doesn't list (KNE, KBV, KSS…) use the Schindler 3300 legend description and say so.
- **3300 components and I/O:** symbols are found from the vector print and described in the bubble too:
  - diodes (with the direction they conduct), LEDs and optocouplers, Zener and suppressor diodes
  - connector pins (`5/11` is pin 5 of 11, with the connector name when it is printed above the pins)
  - signal monitoring points (the board inputs such as `ikts_in`), junction dots, and signal-direction arrows with the drawing they continue on
  - wire colour marks

  Monitoring points, junctions, arrows, board LEDs and wire colours are defined in the print legend (S44100414 p1). Diodes and connector pins use the standard symbol meanings, because the legend does not list them. Generated by a script from the vector PDF, so the 400A scan does not have them.
- The 400A lamp order matches the deck's ASIBNA LED descriptions. The 3300's third ESM asterisk is RTS, the tap the print calls IKTS (after the car and shaft doors).
- **330A:** The glossary uses the S44100156 drawing legend and Miconic HX service manual. Hover or tap marked device names, connectors, and symbols to see what they do. On sheets 5, 7, and 8, the bubbles distinguish relay coils from their contacts, identify key terminal pins, and explain the AC supply and return. Use Search to find the marked sheets for a term.
- **MPH II:** 54 terms at about 100 places on sheets 4, 6 and 8: the supply (T1, 5VPS, ACSC, ACH, ACC, TP1), every stop switch and terminal in the stop string, the front locks and gate, LKF1/LKF2 and GTF1/GTF2 (coil and 5-9 contact), the 29, 40 and 40A relays, the RMH LEDs and the MHC input LEDs. Descriptions are written from the print and the two MPH manuals.
- **Search** also finds individual marked places by name: 3300 connector pins (`SKC 14`), monitoring taps (`ikts`), signal arrows (`+24V-SI`), board LEDs, wires, and titled bubbles such as `TC-X1.3` or `SI4`. Symbol types (`diode`, `junction`) list the sheets where they appear. A term that a tap points to (IKTS → the `ikts` tap) jumps to that tap.

All four elevators use a resistive network solver with a 10 MΩ meter. Each has
sixteen exercises, and each fault can be found by more than one route:
- Clean opens: twelve on the 400A and MPH II, thirteen on the 3300 and 330A (including the fuses SI-10, SI3 and ACSC).
- A high-resistance contact (400A: rear car gate KTC-20 and trail conductor X6:2; 3300: the JHM stop switch and the top landing door KTS-n; 330A: front car gate KTC and the door-feed pendant stop; MPH II: the car station STOP switch and the intermediate front locks). The contact is closed with about 3.3 kΩ resistance. Under load the points after it read part of the supply, which is too little to hold the relay in or light the tap. A reading against a verified return that is neither full nor near 0 V is logged as **low voltage** and ends the bracket like a dead point. A reading across the bad contact shows the drop.
- An open relay coil (400A: the SDOOR and CDOOR coils; 330A: the SDOOR coil; MPH II: the 29 and 40 coils). The coil's feed reads full supply and its return side reads 0 V, so the full supply is across the coil, yet the relay stays dropped: the winding itself is open. A relay picks only when current flows through its coil, so these are found by reading across the coil (or its return side) and comparing with the relay's lamp. On the 3300 the only relays in the chain are RUM and RUM1, latching relays on the CANCNA. Their SET/RESET coils are driven by the board (sheet 23) and have no field terminals, so the exercise opens the RUM SET coil: CANCNA SKC 1/18 reads full supply and REC1 5/12 reads 0 V, and you call the RUM/RUM1 section.

Lamps and ESM taps light, and relay coils hold in, above 60 % of nominal. A model can change these with `meta.ledOn` and `meta.relayHold` (fractions of nominal).

## Reference mode and search
- **Reference** (beside Guided and Challenge, or "Reference only" in the start dialog) is a field reference with no exercise.
  - The exercise in progress is kept, and you get it back by switching to Guided or Challenge.
  - Tap the lamps (400A, 330A and MPH II) or ESM taps (3300) to set them as the equipment shows them. The section between the last lit and the first dark indication is ringed on the print. The panel lists its devices, its test points (terminals first), the coil circuits of any relay contacts in it, and the controller error code if the model has one (400A SMLCD 72–76).
  - Tap any test point for its description and its healthy-circuit voltage to the meter return.
- **Search** (magnifier in the sheet bar, or `/`) looks through the glossary terms (with the sheets where each is marked), the modelled devices, the test points and the sheet titles. Picking a result jumps to it and opens its bubble.
- Lamps can carry an optional `code` in `src/models/<id>.json` (`leds.<k>.code`), shown when that lamp is the first dark one.

## Devices
- Desktop: print on the left, panel on the right.
- Phones and small tablets in portrait: the print sits on top. The indication lamps and meter stay pinned below it, with Guide / Readings / Exercise tabs. Drag the grip bar above the meter up or down to split the screen between print and panel (double-tap it to reset); the split is remembered. Tap the active tab or ▾ to hide the panel and give the print more room. Swipe up in the panel to slide it up over the print and read the rest of the guide (the print keeps its zoom underneath); swipe down at the top, or tap the print, to drop it back. On the Exercise and Readings tabs, Call the fault stays pinned at the bottom, and the guide's next-step buttons stay pinned on the Guide tab.
- Phones in landscape: the print sits on the left with a narrow panel on the right.
- Pinch or scroll to zoom, drag to pan, double-tap to zoom in. Keyboard: `+` `-` `0` zoom, `[` `]` change sheet, `Esc` closes dialogs.
- Progress, including the selected elevator, is saved in the browser, so a reload resumes the exercise.

## Install and offline use
On the GitHub Pages site the trainer can be installed as an app (browser menu → Install app, or Add to Home Screen on iPhone). It then works with no signal, for example in a machine room:
- Installing or first opening the site saves the app and the sheets the exercises use (400A sheets 5, 7, 8, 15; 3300 sheets 8, 13, 15; 330A sheets 5, 7, 8; MPH II sheets 4, 6, 8).
- Any other sheet is saved the first time you open it. **Model notes → Save all sheets for offline use** saves every sheet in one go (about 33 MB).
- A new build replaces the saved copy automatically: the cache is named after a hash of the site's contents.

Opening `index.html` straight from disk (file://) or the single-file offline build works as before, without the offline cache.

## Files
- `src/models/<id>.json`: one model per elevator. Each holds nodes (with hotspot coordinates at 300 dpi), elements, paths, sheet links, lamps, faults, and `meta` (supply, return, units, start sheet, notes). Edit these to correct a model or add exercises. A fault names its `element`; add `faultOhms` to make it a high-resistance fault instead of a clean open. A path can run on through a coil or load to the return (the 400A coil circuits end `… coil feed, coil 14, GND`), and the guide then treats the return as a known 0 V end.
- `src/glossary/<id>.json`: the device descriptions (`terms`) and where each one appears on each sheet (`labels`, boxes at 300 dpi).
- `src/app.html`: the app.
- `print/<id>/sheetNN.png`: the rendered print sheets, loaded one at a time as you open them.
- `index.html`: the built app that GitHub Pages serves. It needs the `print/` folder next to it.
- `manifest.webmanifest`, `sw.js`, `icon-192.png`, `icon-512.png`: the installable-app files, written by `build.py` next to `index.html` (edit `src/sw.js`, not `sw.js`).
- `build.py`:
  - `python3 build.py` rebuilds `index.html` from `src/` and `print/`.
  - `python3 build.py render <id> <print.pdf>` renders a print into `print/<id>/`. This needs `pdftoppm` and Pillow.
  - `python3 build.py --offline` also writes `dist/safety-circuit-trainer-offline.html`, one large file with every sheet inlined. You can open it without the `print/` folder.
  - Every build first checks the models, and `python3 build.py --check` runs only the check. It stops the build with an error when the topology is broken:
    - an element end that is not a node
    - a path step with no element between its nodes
    - a lamp, coil reference or fault that points at something missing
    - a relay contact with no coil

    It warns, and still builds, about:
    - a hotspot, label or link outside its sheet, or a link to a sheet that doesn't exist
    - a fault on a `nofault` element
    - a glossary label whose term is missing
- To add an elevator, add an entry to `ELEVATORS` in `build.py`, render its print, and write `src/models/<id>.json`.

Open the page with `#debug` on the end of the URL to expose a test hook (`window.__t`). In that mode, Shift+Click on the print picks a model coordinate: `[sheet, x, y]` at 300 dpi, ready to paste into a model or glossary. It is logged to the console, copied to the clipboard and shown in a toast.

## Check before use
Open "Model notes" in the app.
- **400A:** the NC/NO reading of a few contacts (ACCESS 7-8, ACCESS_ENABLE 4-3, JRH, STOP_OVRD, RTSC) sets the AUTO path.
- **3300:** check the configuration assumptions, the 36 VDC nominal, and which section each LDU indication covers.
- **330A:** check the supply and starter variants, the door configuration, and the optional stops listed in the model notes.
- **MPH II:** check the door configuration (front only), the RMH board version (DS17/K40A is on Version 2 boards), and that the STOVD override contacts are open in the mode you test.

Confirm these against the equipment.

# Safety Circuit Trainer (prototype)

An interactive safety-circuit troubleshooting exercise. Pick the elevator from the chip in the header or in the
start dialog:

| Elevator | Controller | Print | Supply |
|---|---|---|---|
| 400A | Miconic TX | S44100160 | 110 VAC (ASIB_110) |
| 3300 | LDU | S41326406 | 36 VDC (USK) |

Open the GitHub Pages site, or download the offline build (see Files).

## What's modelled

### 400A
- One complete safety-chain path, traced from the print across sheets 5, 7, 8 and 15.
- Sheet 5: TC transformer → SI-10 → ASIB_110.
- Sheet 8: pit string (ISKD1/2) → RB1/RB2 detour to the ACUM trip contacts on sheet 15 → car-top string → X2-1-2:1 (ISKD3) → overtravel, machine stop, governor and JHM → door relay contacts (ISKD4/5).
- Sheet 7: the SDOOR/CDOOR relay coil circuits (stop switches, gate contacts, hoistway locks), so a gate fault on sheet 7 shows up as an open contact on sheet 8.
- The controller's ISKD1–5 input lamps are shown lit or dark from the start, as they would be on the equipment.

### 3300
- The safety chain from the LDU step-up supply USK through sheets 13 (safety circuit p1) and 15 (p3, KTMB & KSS), returning to 0V at SKC 10/18 on sheet 8.
- Pit, car-top, machine-space and governor contacts, the JHM tool stop, KNE limits, the car door (KTC) and landing door locks (KTS) for three landings, then KNA and the hoistway door contacts back to ISK on WDPNA.
- The LDU's ESM display is shown as on the equipment: the four asterisks on its top row are the taps IUSK (start), ISPT (inspection/access), RTS (tap ikts, car and shaft doors) and ISK (hoistway, end of chain), with `_` for a dead tap (3300 service training slides 78–81).
- The meter is DC and signed: with the red probe on the lower-voltage side the reading is negative, and the app warns you.
- Configuration assumed (shown in "Model notes"): not NYC, KTMB & KSS, single access side (2JHC and NXSDI jumpered), KCBS jumpered, KLSG fitted, three landings. 36 VDC is taken from the field markup "36 VDC on KSS".

### Device descriptions
Hover over a device name or acronym on the print, or tap it on a touch screen, to see what it is.
- **3300:** 288 terms, matched at about 2,000 places on the sheets. Descriptions come from the print legend in the marked-up set (S44100404–417, legend pages 20–22). The CO NX 300-NA diagnostics manual (EJ 41323905) adds board connectors, switches and safety-circuit taps. The commissioning manual (EJ 41323903) and the 3300 service training slides add the WDPNA connector groupings and the tap descriptions.
- **400A:** 191 terms.
  - The legend on sheets 37–40, read by OCR and checked by hand.
  - The 400A sequence-of-operation deck: boards, ASIBNA LEDs and relays, brake contactors and the trip-preparation steps.
  - The Quick Books: SKD lamp meanings (52-QB5), and SMLCD errors 72–76 (Safety110V … SafetyEnd), one for each ISKD section (52-QB4).
  - The 400A print is a scan, so labels were found by OCR and some device names on the sheets are missed.
  - Safety devices that the 400A legend doesn't list (KNE, KBV, KSS…) use the Schindler 3300 legend description and say so.
- The 400A lamp order matches the deck's ASIBNA LED descriptions. The 3300's third ESM asterisk is RTS, the tap the print calls IKTS (after the car and shaft doors).

Both elevators use a resistive network solver with a 10 MΩ meter, so readings are computed, not scripted. Each has
six hidden-open exercises, and each fault can be found by more than one route.

## Devices
- Desktop: print on the left, panel on the right.
- Phones and small tablets in portrait: the print sits on top. The indication lamps and meter stay pinned below it, with Guide / Readings / Exercise tabs. Drag the grip bar above the meter up or down to split the screen between print and panel (double-tap it to reset); the split is remembered. Tap the active tab or ▾ to hide the panel and give the print more room. On the Exercise and Readings tabs, Call the fault stays pinned at the bottom, and the guide's next-step buttons stay pinned on the Guide tab.
- Phones in landscape: the print sits on the left with a narrow panel on the right.
- Pinch or scroll to zoom, drag to pan, double-tap to zoom in. Keyboard: `+` `-` `0` zoom, `[` `]` change sheet, `Esc` closes dialogs.
- Progress, including the selected elevator, is saved in the browser, so a reload resumes the exercise.

## Files
- `src/models/<id>.json`: one model per elevator. Each holds nodes (with hotspot coordinates at 300 dpi), elements, paths, sheet links, lamps, faults, and `meta` (supply, return, units, start sheet, notes). Edit these to correct a model or add exercises.
- `src/glossary/<id>.json`: the device descriptions (`terms`) and where each one appears on each sheet (`labels`, boxes at 300 dpi).
- `src/app.html`: the app.
- `print/<id>/sheetNN.png`: the rendered print sheets, loaded one at a time as you open them.
- `index.html`: the built app that GitHub Pages serves. It needs the `print/` folder next to it.
- `build.py`:
  - `python3 build.py` rebuilds `index.html` from `src/` and `print/`.
  - `python3 build.py render <id> <print.pdf>` renders a print into `print/<id>/`. This needs `pdftoppm` and Pillow.
  - `python3 build.py --offline` also writes `dist/safety-circuit-trainer-offline.html`, one large file with every sheet inlined. You can open it without the `print/` folder.
- To add an elevator, add an entry to `ELEVATORS` in `build.py`, render its print, and write `src/models/<id>.json`.

Open the page with `#debug` on the end of the URL to expose a test hook (`window.__t`).

## Check before use
Open "Model notes" in the app.
- **400A:** the NC/NO reading of a few contacts (ACCESS 7-8, ACCESS_ENABLE 4-3, JRH, STOP_OVRD, RTSC) sets the AUTO path.
- **3300:** check the configuration assumptions, the 36 VDC nominal, and which section each LDU indication covers.

Confirm these against the equipment.

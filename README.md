# Safety Circuit Trainer (prototype)

An interactive troubleshooting exercise built on print S44100160. Open the GitHub Pages site, or download
`index.html` and open it in any browser. It is one self-contained file and works offline.

## What's modelled
- One complete safety-chain path, traced from the print across sheets 5, 7, 8 and 15.
- Sheet 5: TC transformer → SI-10 → ASIB_110.
- Sheet 8: pit string (ISKD1/2) → RB1/RB2 detour to the ACUM trip contacts on sheet 15 → car-top string → X2-1-2:1 (ISKD3) → overtravel, machine stop, governor and JHM → door relay contacts (ISKD4/5).
- Sheet 7: the SDOOR/CDOOR relay coil circuits (stop switches, gate contacts, hoistway locks), so a gate fault on sheet 7 shows up as an open contact on sheet 8.
- A resistive network solver with a 10 MΩ meter. Readings are computed, not scripted.
- Six hidden-open exercises. The symptoms come in pairs, and each fault can be found by more than one route.

## Files
- `src/model.json`: nodes (with hotspot coordinates at 300 dpi), elements, paths, sheet links, LEDs and faults. Edit this to correct the model or add exercises.
- `src/app.html`: the app.
- `build.py`: renders all sheets and inlines everything into `dist/`. Run it with `python3 build.py <print.pdf>`. It needs `pdftoppm` and Pillow. Copy `dist/safety-circuit-trainer.html` to `index.html` to update the site.
- `index.html`: the built app that GitHub Pages serves.

Open the page with `#debug` on the end of the URL to expose a test hook (`window.__t`).

## Check before use
Open "Model notes" in the app. The NC/NO reading of a few contacts (ACCESS 7-8, ACCESS_ENABLE 4-3, JRH, STOP_OVRD, RTSC) sets the AUTO path. Those readings should be confirmed against the equipment.

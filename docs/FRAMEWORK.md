# Dynamic Schematic Companion: framework

This document turns the Safety Circuit Trainer into the foundation of a broader tool: an
equipment-specific companion that keeps the schematic at the centre and layers on everything a
mechanic would otherwise piece together from controller manuals, quick books, error logs and
experience.

It is a plan to build against, not a finished design. Each section says what exists today, what the
framework adds, and the smallest next step.

---

## 1. The problem and the promise

**The problem.** The print is the foundation of troubleshooting, but the print alone doesn't tell you:
- what a device *does* in this controller's logic, or why it is there
- what an LED, display code or error-log entry *means* for the circuit in front of you
- which other circuits a symptom can come from (a door relay dropping out of the safety chain lives
  on another sheet, fed by another string)
- what the equipment's *normal* state looks like, so you know what you are comparing against
- which options are fitted on *this* job, and what that changes

A mechanic who knows the equipment carries all of this in their head. One who doesn't has to stitch
it together from several manuals while standing in a machine room.

**The promise.** You open the job's equipment and get:
1. **The schematic as the main surface.** Every device, terminal and cross-reference on it can be
   tapped.
2. **Context on every device**: what it is, where it is, what it does in the logic, what manual
   says so, and what usually goes wrong with it.
3. **Indications tied to circuits**: LEDs, display codes and error-log entries point to the
   section of the print they cover.
4. **A baseline before you begin.** The equipment's normal readings come from the model, and you
   can set the mode and configuration you're actually in.
5. **A procedure built from the logic.** Verify the meter and return, read the indications, bracket
   the fault, halve the section, confirm with an across reading, call it, and repair, restore and
   verify. Each step is explained from this equipment's own circuit.

## 2. Principles

| # | Principle | What it means in practice |
|---|---|---|
| 1 | **The print is the spine** | Every fact hangs off a place on a sheet: a device, terminal, net or signal. Nothing floats free. |
| 2 | **Every claim cites a source** | Each description, code meaning and expected reading carries `src` (print sheet, manual page, quick book, field note). No citation means it isn't shown as fact. |
| 3 | **Equipment-specific, configuration-aware** | One package per controller and print set. Fitted options, jumpers and modes are explicit, and they change the model, not just the text. |
| 4 | **Computed, not hand-written, where possible** | Expected readings, brackets and the next test come from the circuit model (the solver already does this). Hand-written text explains; it doesn't replace the logic. |
| 5 | **Method over answers** | The tool teaches and supports the baseline method (verify the return, bracket, halve, confirm across). It never jumps to "replace board X" without the readings that prove it. |
| 6 | **Field first** | Works offline in a machine room, one-handed on a phone, with gloves on. |
| 7 | **Safe by design** | It never suggests jumpering or bypassing a safety device. Lockout and test-equipment practice is part of the procedure, not a footnote. |

## 3. What already exists (and where it fits)

The trainer already has most of the bones. The framework generalises them; it doesn't replace them.

| Today (in `src/`) | Framework layer | Gap to close |
|---|---|---|
| `models/<id>.json` → `nodes`, `elements`, `paths` | **Circuit model** (behaviour) | Covers only the safety chain and door-relay circuits; one operating state; no board logic |
| `elements[].kind` = contact, wire, fuse, coil, load, relay | Device behaviour | No mode-dependent contacts (INSP/ACCESS), no timers, no board inputs or outputs beyond sense loads |
| `leds`, `leds.<k>.code`, ESM taps | **Indications** | Only safety-chain lamps; 400A has SMLCD 72–76; no error-log model |
| `relayCoilRefs`, `refs` (sheet links like /7.4) | **Relations** | Not a general graph: no signal tracing across sheets beyond hand-placed links |
| `glossary/<id>.json` → `terms`, `labels` | **Knowledge** (device context) | Descriptions have no structured source citation, function or failure modes |
| `meta.notes`, `condition`, `callSections` | Configuration and state | Free text: configuration choices aren't machine-readable |
| `faults` with debriefs and routes | **Training scenarios** | Good as is; becomes one consumer of the model |
| Solver, guided bracketing, reference mode, search | **Diagnostic engine** | Needs to start from any indication or error code, not just the safety lamps |
| `build.py --check` | **Validation** | Extend it to the new schema and to citations |
| PWA with offline cache | **Delivery** | Per-job package download; private hosting (see §11) |

## 4. Architecture

```
                 ┌─────────────────────────────────────────────┐
  Sources ─────▶ │ AUTHORING PIPELINE                          │
  (prints, PDFs, │ ingest → extract → link → validate → review │
  manuals, QBs,  └───────────────────────┬─────────────────────┘
  field notes)                           ▼
        ┌──────────────────────── EQUIPMENT PACKAGE ───────────────────────┐
        │  sheets/        rendered print + label boxes                     │
        │  knowledge      devices, terminals, signals, sources, notes      │
        │  circuits       nets + elements (today's model), per circuit     │
        │  indications    LEDs, displays, error codes → circuit sections   │
        │  config         options fitted, jumpers, modes, sequence steps   │
        │  scenarios      training faults (today's `faults`)               │
        └───────────────────────────────┬──────────────────────────────────┘
                                        ▼
        ┌──────────────── ENGINE (runs in the browser, offline) ───────────┐
        │  solve(circuits, config, mode, fault?)  → voltages, relay states │
        │  baseline(config, mode)                 → expected readings      │
        │  locate(indications, errorLog)          → suspect sections       │
        │  plan(section, readings)                → next best test + why   │
        └───────────────────────────────┬──────────────────────────────────┘
                                        ▼
        ┌──────────────────────── SURFACES ────────────────────────────────┐
        │  Print view · Device card · Indication panel · Error log reader  │
        │  Procedure (guided) · Reference · Trainer (exercises) · Job log  │
        └──────────────────────────────────────────────────────────────────┘
```

The package is plain JSON plus images, as today. The engine is the existing solver and bracketing
code, extended. Surfaces are the existing app panels, plus a device card, an error-log reader and a
job log.

## 5. The equipment package: data model

> The JSON below shows the shape of each file. Device and code names are real ones from the 400A model; fields such as `when`, `clears` and `failureModes` are illustrative until filled in from a cited source.

One folder per equipment type and print set, for example `packages/schindler-400a-S44100160/`. A job
picks a package and a configuration.

### 5.1 `package.json`: identity and configuration
```json
{
  "id": "schindler-400a-S44100160",
  "make": "Schindler", "model": "400A", "controller": "Miconic TX",
  "drawing": "S44100160", "supply": { "nominal": 120, "unit": "VAC" },
  "sources": {
    "print": { "title": "S44100160 schematic", "kind": "print" },
    "qb52":  { "title": "Quick Book 52", "kind": "manual" },
    "seq":   { "title": "400A sequence-of-operation deck", "kind": "training" }
  },
  "options": {
    "rearDoor":  { "label": "Rear door fitted", "default": true,  "src": ["print:7"] },
    "acum":      { "label": "ACUM fitted",      "default": true,  "src": ["print:15"] }
  },
  "modes": {
    "AUTO":   { "label": "Automatic, idle at landing, doors closed" },
    "INSP_CT":{ "label": "Car-top inspection" },
    "ACCESS": { "label": "Hoistway access" }
  }
}
```
`options` and `modes` are referenced by circuit elements (§5.3), so choosing "no rear door" or
"car-top inspection" changes the circuit the solver sees, the baseline and the procedure.

### 5.2 `knowledge.json`: devices, terminals and signals
This grows out of `glossary.terms`, with structure added:
```json
{
  "devices": {
    "SDOOR": {
      "name": "Shaft door relay", "type": "relay",
      "location": "ASIBNA board, control cabinet",
      "function": "Picks when every hoistway lock is made; its 3-4 contact closes the safety chain between ISKD3 and ISKD4. Its 1-2 contact signals the ASILOG.",
      "coil": { "terminals": ["13", "14"], "rating": "120 VAC", "src": ["print:7"] },
      "contacts": [ { "pins": "3-4", "circuit": "safety", "sheet": 8, "src": ["print:8"] },
                    { "pins": "1-2", "circuit": "asilog-in", "src": ["print:9"] } ],
      "failureModes": [ "open coil (relay won't pick with full voltage across 13-14)",
                        "contact 3-4 high resistance" ],
      "related": ["CDOOR", "SDOOR20", "ISKD4"],
      "src": ["print:7", "seq:12"],
      "verified": { "by": "field", "date": "2026-12-03" }
    }
  },
  "terminals": { "X2-1-3:3": { "device": "ASIBNA", "net": "sdoor-feed", "access": "terminal" } },
  "signals":   { "ium-a":    { "from": "CANCNA", "meaning": "...", "src": ["print:23"] } }
}
```
`labels` (the boxes on each sheet) stay as they are, but point at device or terminal ids instead of
free text.

### 5.3 `circuits/<id>.json`: behaviour
This is today's model format split by circuit, with three additions:
- **`when`** on an element: it is only present or closed in some options or modes, e.g.
  `{"id":"jrec","kind":"contact","when":{"closed":{"mode":["AUTO"]}}}`.
- **`board`** elements for logic that isn't a plain contact: a sense input that sets a flag, an
  output that drives a relay, a latching relay with SET/RESET (RUM on the 3300).
- **`xref`** on a node: the signal leaves this circuit and continues in another
  (`{"to":"door-relays","node":"X2133"}`). This generalises `relayCoilRefs` and `refs`, so the engine can follow
  a symptom across sheets.

### 5.4 `indications.json`: LEDs, displays and the error log
```json
{
  "lamps": {
    "ISKD4": { "node": "ISKD4", "means": "Safety chain made through SDOOR/SDOOR-20",
               "dark": { "section": ["X5118", "ISKD4"], "error": "SMLCD 75" }, "src": ["qb52:4"] }
  },
  "errors": {
    "75": {
      "text": "SafetyRTS", "meaning": "Safety chain lost after the door relays (ISKD4)",
      "when": "Raised when ISKD4 drops while the chain before it is made",
      "sections": [["X5118", "ISKD4"]], "circuits": ["safety", "door-relays"],
      "firstChecks": ["Check ISKD3/ISKD4 lamps", "Follow /7.4 to the SDOOR coil"],
      "clears": "Self-clears when the chain is made; latched entries stay in the log",
      "src": ["qb52:4"]
    }
  }
}
```
Every error points to circuit **sections**, which the engine already knows how to bracket. That
makes "the error log says 75" a starting bracket, the same as "ISKD4 is dark".

### 5.5 `sequence.json`: normal operation, step by step
The baseline isn't one state. A run is a sequence: call registered → doors close → locks made →
door relays pick → safety made → brake and drive enable → run → stop → doors open. Each step lists
which relays are picked and which lamps are lit, and points to the circuits involved. This lets
the tool answer "the car stops at step 4: what should be true here, and what isn't?"

### 5.6 `scenarios.json` and `notes.json`
- **Scenarios** are today's `faults`, unchanged: training exercises are one use of the package.
- **Notes** are field knowledge attached to a device, terminal or error, with author, date and
  equipment serial or job if relevant. For example: "On this vintage the CDOOR-20 coil fails open
  more often than the gate contact." They're shown separately from manual facts and marked as field
  experience.

## 6. The engine

All of it stays client-side and offline. It reuses `solve()`, `currentBrackets()`, `bestSplit()`
and `refBracket()` from `src/app.html`.

| Function | Input | Output | Built from |
|---|---|---|---|
| `baseline(config, mode)` | options, mode | expected voltage at every test point, relay states, lamps | `solve()` with `when` filters |
| `locate(indications, errorLog)` | lamps as seen, error codes | ranked suspect sections across circuits | `refBracket()` generalised to indications plus errors |
| `plan(section, readings)` | the current bracket, readings so far | next best test point, with the reason | `bestSplit()` plus access cost (terminal is cheapest, then device, then board) |
| `explain(reading)` | one meter reading | what it proves, what it doesn't, what it implies | `interpret()` (already written) |
| `follow(node)` | a node with `xref` | the continuing circuit and sheet | `relayCoilRefs`, `refs` |

One rule ties the engine together: **a symptom is a section, and a section is something you can
bracket.** Lamps, ESM taps, error codes and "the relay won't pick" all reduce to a start and end on
a path. The method is then the same everywhere.

## 7. The procedure: one baseline method for every circuit

The guide already follows this; the framework makes it explicit and reusable for any circuit:

1. **Set the context.** Pick the configuration and the mode you're in. The baseline is now known.
2. **Read the indications and the log.** Lamps, display, error log (first entry first, active
   versus latched). `locate()` proposes the suspect sections.
3. **Prove the meter and the return.** Read a known source against the return you'll use.
4. **Bracket.** Last live point to first dead point inside the suspect section.
5. **Halve.** `plan()` suggests the accessible point that splits the bracket best.
6. **Confirm across.** Full supply across an open, part of it across high resistance, full supply
   across a coil whose relay won't pick.
7. **Call, repair, restore, verify.** Return to the baseline: lamps lit, error cleared, test run.
   Then log what you found.

Every step shows *why* it applies on this equipment: the device card, the manual citation and the
computed expectation.

## 8. Surfaces

- **Print view** (exists): tap a device to open its card, tap a terminal to read it, and follow an
  `xref` to its sheet.
- **Device card** (new): function, location, coil and contacts with links to each sheet,
  failure modes, related indications, field notes and sources.
- **Indication panel** (exists for safety lamps): extends to every modelled lamp and display.
- **Error log reader** (new): enter or paste codes, get the meaning, sections and first checks,
  with a "start the procedure here" button.
- **Procedure / guided** (exists): driven by `locate()` and `plan()` for any circuit.
- **Reference** (exists): set the indications as seen, and see the bracketed section and its test
  points.
- **Trainer** (exists): scenarios, challenge mode and debriefs.
- **Job log** (new): readings, findings and notes per job, kept on the device and exportable.

## 9. Authoring pipeline: how content gets in

This is where most of the work is. Make it repeatable and reviewable.

1. **Ingest the print.** `build.py render` exists. For vector PDFs, extract labels, pins and
   signal arrows automatically (already done for the 3300). For scans, use OCR and a person checks
   the result (as for the 400A).
2. **Ingest the manuals.** Split them into page-cited chunks and index them locally. Error tables
   and LED tables are pulled into `indications.json` drafts.
3. **Link.** An in-app editor grows from the `#debug` coordinate picker: draw a device box, tie it
   to a device id, place terminals, draw an element between two nodes, attach a citation.
4. **Validate.** `build.py --check` extends to:
   - every element end is a node
   - every lamp, error section and `xref` resolves
   - every fact has a source
   - options and modes referenced by `when` exist
   - the baseline in each mode matches the stated lamp states in `sequence.json`
5. **Review.** Each fact carries `verified: none | desk | field` and who verified it. Unverified
   facts are shown, but flagged.
6. **Publish.** A package is versioned. The app downloads a package per job and keeps it for
   offline use.

**Scenario check.** For every package, the audit used in this session becomes a standing test:
1. Every scenario's lamps match its debrief.
2. Every fault can be isolated by readings.
3. The call list highlights exactly the right item.
4. Every healthy section produces no false bracket.

## 10. Assistant (later, optional)

A question box ("why is ISKD4 dark when SDOOR is picked?") answers only from the package:
- the circuit model
- the cited manual chunks
- field notes

It shows its citations and says when the package doesn't cover the question. It never invents
readings; it asks the engine. It is grounded, local-first and optional: the companion must be
fully useful without it.

## 11. Content rights and safety (decide before scaling)

- **OEM documents are copyrighted.** The prints carry reproduction notices, and this repository is
  public with GitHub Pages enabled. Before adding manuals, error tables or more prints, decide on
  private hosting and access control (for example a private repository and an authenticated host,
  or a per-user package download). Keep OEM text as citations and short excerpts, and put
  explanations in your own words.
- **Safety.** Procedures include lockout and tagout, meter category and rating checks, and
  "prove your meter" as standard steps. No content suggests jumpering or bypassing a safety device
  to restore service. Running on a jumper is presented only as a hazard to recognise.
- **Field responsibility.** The companion supports qualified mechanics. The equipment, the print
  revision on site and the adjuster's or OEM's procedures take precedence, and the app says so.

## 12. Roadmap

Each phase ships something usable and keeps the four current elevators working.

| Phase | Deliverable | Concretely |
|---|---|---|
| **0. Formalise** | Package schema plus a migration of the four models | JSON Schema for §5; `build.py` reads packages; existing `models/` and `glossary/` are converted by script; the scenario audit becomes `build.py --audit` |
| **1. Device cards** | Structured knowledge with citations | Convert the glossary into `devices`; card UI; `src` and `verified` shown; start with the 400A safety and door-relay devices |
| **2. Indications and error log** | Error codes → sections → procedure | 400A SMLCD 72–76 first (already partly in `leds.code`), then 3300 ESM and LDU codes and MPH II MHC LEDs; error-log reader UI |
| **3. Modes and configuration** | `when` on elements, mode picker | AUTO, car-top inspection and access for one elevator; baseline per mode; the configuration in Model notes becomes machine-readable |
| **4. Related circuits** | `xref` cross-circuit tracing | Door operator, brake and drive enable for one elevator; "safety made but car won't run" scenarios |
| **5. Sequence of operation** | Step-by-step expected state | One elevator end to end; "stuck at step N" diagnosis |
| **6. Authoring tools** | In-app linker and ingestion scripts | So adding a fifth piece of equipment takes days, not weeks |
| **7. Field mode** | Job log, notes, per-job package | Readings capture, exportable report, field notes feeding back into packages |
| **8. Assistant** | Grounded Q&A | Only after phases 1–2 give it something to cite |

**Suggested first slice:** do phases 0–2 for the **400A** only. It already has the richest
documentation (sequence deck, Quick Books 52-QB4 and QB5, SMLCD codes), and it would prove the
whole chain: device card → indication → error → section → procedure.

## 13. Decisions needed from you

1. **Who is it for first?** Your own field use, a crew, or a wider group? This decides hosting and
   access (§11).
2. **Which equipment first?** The suggestion is the 400A. Is there a controller you see more often
   in the field?
3. **Which sources can you provide** for that equipment? Controller manual, error-code tables, the
   sequence of operation, and your own field notes.
4. **The first circuit beyond the safety chain:** door operator, brake, or drive enable?
5. **Field notes:** should they stay personal, or be shared with others who use the same package?

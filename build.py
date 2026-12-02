#!/usr/bin/env python3
"""Build the trainer.

The site is index.html plus the rendered print sheets in print/<elevator>/sheetNN.png,
which the page loads one sheet at a time.

Usage:
  python3 build.py                          build index.html from src/ and print/
  python3 build.py render <elevator> <pdf>  render a print PDF into print/<elevator>/
  python3 build.py --offline                also write dist/safety-circuit-trainer-offline.html,
                                            one large file with every sheet inlined
  python3 build.py --from-index             recover print/400a/ from an old single-file index.html
  python3 build.py --check                  only check the models (also run before every build)

The normal build also writes the installable-app files next to index.html: manifest.webmanifest,
sw.js (the offline cache, keyed by a hash of the site's contents) and icon-192.png / icon-512.png.

Elevators are listed in ELEVATORS below; each needs src/models/<id>.json. An optional
src/glossary/<id>.json ({"terms": {TERM: {d, loc?, m?}}, "labels": {sheet: [[x, y, w, h, TERM], ...]}},
coordinates at 300 dpi) gives the hover descriptions for acronyms on the sheets.
"""
import base64, glob, hashlib, json, os, struct, subprocess, sys, tempfile, zlib

ROOT = os.path.dirname(os.path.abspath(__file__))

TITLES_400A = {1: "Control cabinet overview", 2: "Car wiring overview", 3: "Power distribution", 4: "Extras overview",
          5: "Power supply fusing", 6: "24V distribution", 7: "Door locks", 8: "Safety circuit", 9: "Processor I/O",
          10: "Processor I/O", 11: "Processor I/O", 12: "Brake", 13: "VF33 BR/PMS 420 machine",
          14: "VF44 BR/PMS 420 machine", 15: "Misc. (ACUM)", 16: "Lighting", 17: "Twisted pair/spares",
          18: "Lift LON bus", 19: "Door operator", 20: "Cab I/O/SRM", 21: "Cab fixtures", 22: "Cab I/O optional",
          23: "Lift I/O optional", 24: "Lift fixtures", 25: "Group LON", 26: "Group I/O", 27: "Group I/O optional",
          28: "Group I/O optional 2nd car", 29: "Group fixtures", 30: "Status panel", 31: "RS485 group bus",
          32: "Wiring hints", 33: "HIOMRL board addresses", 34: "Wiring hints LON bus", 35: "Local code I/O",
          36: "EMP panel", 37: "Legend", 38: "Legend", 39: "Legend", 40: "Legend"}

def _ranges(spec):
    out = {}
    for pages, title in spec:
        a, b = (pages, pages) if isinstance(pages, int) else pages
        for n in range(a, b + 1):
            out[n] = title + (" p%d" % (n - a + 1) if b > a else "")
    return out

# Master set S41326406: sheet number = PDF page
TITLES_3300 = _ranges([((1, 2), "Index"), (3, "Building power 208V"), (4, "Building power 480V"),
    (5, "Building power (drive 480V)"), (6, "Building power (drive 208V)"), (7, "Lift supply RCC"),
    ((8, 11), "Lift supply LDU"), (12, "Car supply"), ((13, 22), "Safety circuit"), (23, "Landing system"),
    (24, "Safety circuit NYC"), ((25, 30), "Control (FI GL)"), ((31, 38), "Control (FI GS)"),
    ((39, 40), "Drive Yaskawa 200V"), ((41, 42), "Drive Yaskawa 400V"), ((43, 44), "Drive VAF"),
    ((45, 46), "Door drive interface"), (47, "Door drive Varidor"), ((48, 52), "Group interconnections"),
    ((53, 55), "Duplex common riser LOP"), ((56, 59), "Earthquake / EMP / shunt trip"),
    ((60, 63), "EMT / access control / fire service"), (64, "Supervisory panel"), (65, "PBM wiring"),
    ((66, 67), "Installation travel, car panel"), (68, "Installation travel, MR panel"),
    (69, "Traveling cable connections"), ((70, 73), "Legend")])
TITLES_3300.update({13: "Safety circuit p1", 15: "Safety circuit p3 (KTMB & KSS)", 16: "Safety circuit p4 (KTMB only)",
                    19: "Safety I/O p7", 23: "Landing system"})

# HX-NI/MOD drawing S44100156: sheet number = PDF page.
TITLES_330A = _ranges([
    (1, "System overview"), (2, "Pump motor"), (3, "Single-phase softstart"),
    (4, "Power supply (QKS16-VF, IDD-P)"), (5, "Power supply (TDC)"),
    (6, "Transformer wiring (single phase)"), (7, "Door locks"), (8, "Safety circuit (HX-NI)"),
    (9, "Machine-room I/O"), (10, "Landing zone detectors (CEDES)"), (11, "Cab lighting and alarm"),
    (12, "Cab I/O"), (13, "Car station fixtures"), (14, "Auxiliary car station fixtures"),
    (15, "Door operator (QKS16-VF)"), (16, "Door operator (QKS14 and QKS15)"),
    ((17, 19), "Group fixtures"), (20, "Group inputs"), (21, "Status panel"), (22, "EMP panel"),
    (23, "330A APE system (QKS16-VF)"), (24, "330A APE system (QKS14 and QKS15)"),
    (25, "Lift I/O (HFI box)"), (26, "Lift I/O (HF box)"), (27, "Extras overview"),
    ((28, 29), "Wiring hints"), (30, "Machine-room phone wiring"), (31, "Group I/O (HFI box)"),
    (32, "Cab I/O (CFI box)"), (33, "Door operator (GAL MOVFR)"), (34, "CFI box"),
    (35, "Pump motor (separable controller)"), (36, "Safety circuit (separable controller)"),
    (37, "Machine-room I/O (separable controller)"), (38, "Fire control logic"),
    ((39, 40), "Fire control logic (Seattle)"), (41, "Pump motor (separable controller)"),
    (42, "Cab lighting and alarm"), (43, "Cab I/O"), (44, "Wiring hints"),
    (45, "Lift LON bus wiring hint"), (46, "HX MOD LON bus wiring overview"),
    (47, "Group LON bus wiring hints"), (48, "Door operator (IDD-P)"),
    (49, "CE electronics interface"), (50, "External softstarter (inside delta)"),
    (51, "External softstarter (inline)"), ((52, 54), "Legend"),
])

# MPH II drawing 7265C30: sheet number = PDF page; the print is organized by column ("COL. n").
TITLES_MPH2 = {1: "Col 1 · Single-car system overview", 2: "Col 2 · Multi-car system", 3: "Col 3 · Motor starting",
    4: "Col 4 · AC power supply", 5: "Col 5 · 24 VDC power supply", 6: "Col 6 · Safety circuit and door locks",
    7: "Col 7 · Starter and valve circuits", 8: "Col 8 · MHC inputs (K29, K40)", 9: "Col 9 · Inspection and door power inputs",
    10: "Col 10 · Run and leveling circuits", 11: "Col 11 · Fire service and emergency power inputs",
    12: "Col 12 · Car lighting, alarm and fan", 13: "Col 13 · Main car station", 14: "Col 14 · Main car station (cont.)",
    15: "Col 15 · Main car station (cont.)", 16: "Col 16 · Auxiliary car station", 17: "Col 17 · Car station data links (HVM)",
    18: "Col 18 · Car station data links (FCB)", 19: "Col 19 · Trail cable hookup", 20: "Col 20 · Door operator wiring",
    21: "Col 21 · Safety edge / ray wiring", 22: "Col 22 · Car-top wiring (WID door operators)",
    23: "Col 23 · Top terminal limits and door locks", 24: "Col 24 · Top terminal access switches",
    25: "Col 25 · Corridor pushbutton wiring", 26: "Col 26 · Corridor pushbuttons and hall lanterns",
    27: "Col 27 · Corridor pushbuttons and hall lanterns", 28: "Col 28 · Corridor pushbuttons and hall lanterns",
    29: "Col 29 · Multicar main hall FCB link", 30: "Col 30 · Multicar aux FCB link", 31: "Col 31 · Hallway horizontal PI",
    32: "Col 33 · Multicar hallway fire signals", 33: "Col 34 · Status panel / emergency power data link",
    34: "Col 35 · Controller switch settings", 35: "Col 36 · Cab/corridor horizontal PI with FCB",
    36: "Col 37 · Multicar car-to-car connections", 37: "Col 38 · Remotely mounted power modules",
    38: "Col 39 · Connector reference (power module, car station)", 39: "Col 40 · Connector reference (MPH–RMH ribbon)",
    40: "Col 41 · Connector reference", 41: "Col 42 · Connector reference", 42: "Col 43 · Connector reference",
    43: "Col 31A · Multicar hallway PI", 44: "Col 11A · Inputs (software v8.8 and later)", 45: "Col 13A · Main car station",
    46: "Soft-start motor wiring", 47: "Col 6A · Top front / bottom rear access switches",
    48: "Col 23A · Top terminal limits and door locks", 49: "Col 6B · Bottom front / top rear access switches",
    50: "Col 23B · Top terminal limits and door locks"}

ELEVATORS = {
    "400a": {"name": "400A", "sub": "Miconic TX · print S44100160", "titles": TITLES_400A, "colors": None},
    "3300": {"name": "3300", "sub": "LDU · print S41326406", "titles": TITLES_3300, "colors": 16},
    "330a": {"name": "330A", "sub": "Miconic HX · print S44100156", "titles": TITLES_330A, "colors": None},
    "mph2": {"name": "MPH II", "sub": "MPH II hydro · print 7265C30", "titles": TITLES_MPH2, "colors": None},
}

def render(eid, pdf):
    """Render every page of a print to print/<eid>/sheetNN.png (200 dpi, palette PNG)."""
    from PIL import Image
    out = os.path.join(ROOT, "print", eid)
    os.makedirs(out, exist_ok=True)
    colors = ELEVATORS[eid]["colors"]
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", "200", "-png"] + ([] if colors else ["-gray"]) + [pdf, os.path.join(td, "s")], check=True)
        for f in sorted(glob.glob(os.path.join(td, "s-*.png"))):
            n = int(f.rsplit("-", 1)[1].split(".")[0])
            im = Image.open(f)
            im = im.convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT) if colors else im.convert("L").quantize(colors=8)
            im.save(os.path.join(out, "sheet%02d.png" % n), optimize=True)
    print("rendered", len(glob.glob(os.path.join(out, "sheet*.png"))), "sheets into", out)

def extract_from_index():
    """Recover the 400A sheets from an old single-file index.html (sheets inlined as data URIs)."""
    h = open(os.path.join(ROOT, "index.html")).read()
    i = h.index("const SHEETS = ") + len("const SHEETS = ")
    sheets, _ = json.JSONDecoder().raw_decode(h[i:])
    out = os.path.join(ROOT, "print", "400a"); os.makedirs(out, exist_ok=True)
    for n, uri in sheets.items():
        open(os.path.join(out, "sheet%02d.png" % int(n)), "wb").write(base64.b64decode(uri.split(",", 1)[1]))

def elevator_data(inline):
    data = {}
    for eid, cfg in ELEVATORS.items():
        files = sorted(glob.glob(os.path.join(ROOT, "print", eid, "sheet*.png")))
        if not files:
            sys.exit("No sheets in print/%s. Run: python3 build.py render %s <print.pdf>" % (eid, eid))
        nums = [int(os.path.basename(f)[5:7]) for f in files]
        d = {"name": cfg["name"], "sub": cfg["sub"], "model": json.load(open(os.path.join(ROOT, "src", "models", eid + ".json"))),
             "titles": {n: cfg["titles"].get(n, "Sheet %d" % n) for n in nums}, "sheets": nums, "dir": "print/%s/" % eid}
        gp = os.path.join(ROOT, "src", "glossary", eid + ".json")
        if os.path.exists(gp):
            d["gloss"] = json.load(open(gp))
        if inline:
            d["inline"] = {n: "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode() for n, f in zip(nums, files)}
        data[eid] = d
    return data

# ---------------- installable app (PWA) ----------------
# Sheets every exercise uses: cached when the app is installed, so the exercises work with no signal.
CORE_SHEETS = {"400a": [5, 7, 8, 15], "3300": [8, 13, 15], "330a": [5, 7, 8], "mph2": [4, 6, 8]}
APP_NAME, APP_SHORT, THEME, BG = "Safety Circuit Trainer", "SC Trainer", "#1d4ed8", "#ffffff"
PWA_HEAD = ('<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="%s">\n'
            '<link rel="icon" type="image/png" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-192.png">' % THEME)

def png(size, pixel):
    """Encode an RGB PNG with the standard library: pixel(x, y) -> (r, g, b) for 0 <= x, y < 1."""
    rows = b"".join(b"\0" + bytes(c for x in range(size) for c in pixel((x + .5) / size, (y + .5) / size)) for y in range(size))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")

def icon_pixel(x, y):
    """App icon: a meter face (white ring, needle and probe dot) on the accent blue, kept inside the
    maskable safe zone so it survives any launcher shape."""
    import math
    blue, white = (0x1d, 0x4e, 0xd8), (255, 255, 255)
    dx, dy = x - .5, y - .5
    r = math.hypot(dx, dy)
    if abs(r - .27) < .035 and dy < .12: return white                     # dial arc, open at the bottom
    a = math.radians(-50)                                                 # needle from the centre, up and right
    ux, uy = math.sin(a + math.pi / 2.5), -math.cos(a + math.pi / 2.5)
    t = dx * ux + dy * uy
    if 0 <= t <= .22 and abs(dx * uy - dy * ux) < .028: return white
    if r < .055: return white                                             # needle hub
    if abs(dx) < .02 and .17 < dy < .33: return white                     # probe lead
    return blue

def write_pwa():
    """manifest.webmanifest, the icons and sw.js. All paths are relative, so the site works from any folder
    (GitHub Pages serves it under /<repo>/)."""
    icons = []
    for size in (192, 512):
        name = "icon-%d.png" % size
        open(os.path.join(ROOT, name), "wb").write(png(size, icon_pixel))
        icons.append({"src": name, "sizes": "%dx%d" % (size, size), "type": "image/png", "purpose": "any maskable"})
    manifest = {"name": APP_NAME, "short_name": APP_SHORT, "description": "Practise finding faults in elevator safety circuits on the real prints, with a simulated meter.",
                "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
                "background_color": BG, "theme_color": THEME, "icons": icons}
    open(os.path.join(ROOT, "manifest.webmanifest"), "w").write(json.dumps(manifest, indent=1) + "\n")
    core = ["./", "index.html", "manifest.webmanifest"] + [i["src"] for i in icons]
    core += ["print/%s/sheet%02d.png" % (e, n) for e, ns in CORE_SHEETS.items() for n in ns
             if os.path.exists(os.path.join(ROOT, "print", e, "sheet%02d.png" % n))]
    # the cache name changes whenever any served file changes, so an update replaces the old cache
    h = hashlib.sha256()
    for f in ["index.html", "manifest.webmanifest"] + [i["src"] for i in icons] + sorted(glob.glob(os.path.join(ROOT, "print", "*", "sheet*.png"))):
        h.update(f.encode()); h.update(open(os.path.join(ROOT, f), "rb").read())
    sw = open(os.path.join(ROOT, "src", "sw.js")).read()
    sw = sw.replace("/*__CACHE__*/\"dev\"", json.dumps("sct-" + h.hexdigest()[:12])).replace("/*__CORE__*/[]", json.dumps(core))
    open(os.path.join(ROOT, "sw.js"), "w").write(sw)
    print("sw.js cache", "sct-" + h.hexdigest()[:12], "·", len(core), "files pre-cached")

# ---------------- model checks ----------------
def png_size(path):
    """(width, height) from a PNG header, without an imaging library."""
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])

def validate():
    """Check every model and glossary against itself and the rendered sheets. Prints warnings; returns the
    number of errors, which are broken topology (or links the app would crash on)."""
    errors = warnings = 0
    def err(eid, msg):
        nonlocal errors; errors += 1; print("  ERROR %s: %s" % (eid, msg))
    def warn(eid, msg):
        nonlocal warnings; warnings += 1; print("  warning %s: %s" % (eid, msg))
    for eid in ELEVATORS:
        m = json.load(open(os.path.join(ROOT, "src", "models", eid + ".json")))
        nodes, els = m.get("nodes", {}), m.get("elements", [])
        meta = m.get("meta", {})
        el_by = {e["id"]: e for e in els}
        sizes = {int(os.path.basename(f)[5:7]): png_size(f) for f in glob.glob(os.path.join(ROOT, "print", eid, "sheet*.png"))}
        k = 200 / meta.get("coordDpi", 300)
        def on_sheet(where, sheet, x, y, w=0, h=0):
            if sheet not in sizes: warn(eid, "%s: sheet %s does not exist" % (where, sheet)); return
            W, H = sizes[sheet]
            if not (0 <= x * k and (x + w) * k <= W and 0 <= y * k and (y + h) * k <= H):
                warn(eid, "%s: [%s, %s, %s] is outside sheet %s (%dx%d px at 200 dpi)" % (where, sheet, x, y, sheet, W, H))
        # topology: these break the solver or the guide
        for i, e in enumerate(els):
            if "id" not in e: err(eid, "element #%d has no id" % i); continue
            for end in ("a", "b"):
                if e.get(end) not in nodes: err(eid, "element %s: end %s = %r is not a node" % (e["id"], end, e.get(end)))
            if e.get("kind") in ("coil", "load") and not e.get("ohms"): err(eid, "element %s: %s needs ohms" % (e["id"], e["kind"]))
            if e.get("kind") == "relay" and not any(c.get("kind") == "coil" and c.get("relay") == e.get("relay") for c in els):
                err(eid, "element %s: no coil drives relay %r" % (e["id"], e.get("relay")))
            if "pos" in e: on_sheet("element %s pos" % e["id"], *e["pos"][:3])
        if len(el_by) != len(els): err(eid, "duplicate element ids")
        for src in ("source", "ret"):
            if meta.get(src, "GND") not in nodes: err(eid, "meta.%s = %r is not a node" % (src, meta.get(src)))
        pairs = {(e.get("a"), e.get("b")): e for e in els}
        pairs.update({(e.get("b"), e.get("a")): e for e in els})
        path_nodes = {p["id"]: p["nodes"] for p in m.get("paths", [])}
        for p in m.get("paths", []):
            for n in p["nodes"]:
                if n not in nodes: err(eid, "path %s: node %r does not exist" % (p["id"], n))
            for a, b in zip(p["nodes"], p["nodes"][1:]):
                if (a, b) not in pairs: err(eid, "path %s: no element joins %s and %s" % (p["id"], a, b))
        grouped_elements = set()
        for s in meta.get("callSections", []):
            label = "call section %r" % s.get("name")
            order = path_nodes.get(s.get("path"), [])
            ends = s.get("nodes", [])
            points = [nodes.get(n, {}) for n in ends]
            if (len(ends) != 2 or any(n not in order for n in ends)
                    or any(not n.get("hs") or n.get("return") for n in points)):
                err(eid, "%s needs two non-return test points on its path" % label)
                continue
            i, j = map(order.index, ends)
            if i >= j or any(nodes.get(n, {}).get("hs") for n in order[i + 1:j]):
                err(eid, "%s needs ordered endpoints with no test point between them" % label)
                continue
            members = [pairs.get((a, b)) for a, b in zip(order[i:j], order[i + 1:j + 1])]
            callable_members = [e for e in members if e and not e.get("nofault")]
            if len(callable_members) < 2 or any(e and e.get("kind") not in ("contact", "wire", "fuse") for e in members):
                err(eid, "%s needs at least two callable elements in a section of contacts, wires, or fuses" % label)
            member_ids = {e.get("id") for e in callable_members}
            if grouped_elements & member_ids:
                err(eid, "%s overlaps another call section" % label)
            grouped_elements.update(member_ids)
        for key, l in m.get("leds", {}).items():
            if l.get("node") not in nodes: err(eid, "lamp %s: node %r does not exist" % (key, l.get("node")))
            if l.get("hs"): on_sheet("lamp %s" % key, *l["hs"][:3])
        for r, c in m.get("relayCoilRefs", {}).items():
            if c.get("path") not in {p["id"] for p in m.get("paths", [])}: err(eid, "relayCoilRefs %s: path %r does not exist" % (r, c.get("path")))
            if c.get("goto"): on_sheet("relayCoilRefs %s goto" % r, *c["goto"][:3])
        for f in m.get("faults", []):
            e = el_by.get(f.get("element"))
            if not e: err(eid, "fault %s: element %r does not exist" % (f.get("id"), f.get("element")))
            elif e.get("nofault"): warn(eid, "fault %s: element %s is marked nofault" % (f["id"], e["id"]))
            if "faultOhms" in f and not (isinstance(f["faultOhms"], (int, float)) and f["faultOhms"] > 0): warn(eid, "fault %s: faultOhms must be a positive number" % f["id"])
            for fld in ("debrief", "routes"):
                if not f.get(fld): warn(eid, "fault %s has no %s" % (f.get("id"), fld))
        # print positions and links
        for nid, n in nodes.items():
            for h in n.get("hs", []): on_sheet("node %s hotspot %s" % (nid, h[3] if len(h) > 3 else ""), *h[:3])
        for r in m.get("refs", []):
            on_sheet("ref %s from" % r.get("label"), *r["from"][:3])
            if r["to"][0] not in sizes: warn(eid, "ref %s: target sheet %s does not exist" % (r.get("label"), r["to"][0]))
            else: on_sheet("ref %s to" % r.get("label"), *r["to"][:3])
        if meta.get("ledFocus"): on_sheet("meta.ledFocus", *meta["ledFocus"][:3])
        for s in meta.get("exSheets", []) + [meta.get("startSheet")]:
            if s is not None and s not in sizes: warn(eid, "meta: sheet %s does not exist" % s)
        # glossary: every label points at a term, and sits on the sheet
        gp = os.path.join(ROOT, "src", "glossary", eid + ".json")
        if os.path.exists(gp):
            g = json.load(open(gp)); terms = g.get("terms", {}); missing = {}
            for sheet, labels in g.get("labels", {}).items():
                for lab in labels:
                    if lab[4] not in terms: missing.setdefault(lab[4], []).append(int(sheet))
                    on_sheet("glossary %s" % lab[4], int(sheet), *lab[:4])
            for t, sh in sorted(missing.items()):
                warn(eid, "glossary label %r (sheets %s) has no entry in terms" % (t, ", ".join(map(str, sorted(set(sh))))))
    print("model check: %d error(s), %d warning(s)" % (errors, warnings))
    return errors

def build(offline):
    html = open(os.path.join(ROOT, "src", "app.html")).read()
    def write(path, data, pwa):
        out = html.replace("/*__ELEVATORS__*/null", json.dumps(data, separators=(",", ":"))).replace("<!--__PWA__-->", PWA_HEAD if pwa else "")
        open(path, "w").write(out)
        print(path, "%.1f MB" % (os.path.getsize(path) / 1e6))
    write(os.path.join(ROOT, "index.html"), elevator_data(False), True)
    write_pwa()
    if offline:
        os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
        write(os.path.join(ROOT, "dist", "safety-circuit-trainer-offline.html"), elevator_data(True), False)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["render"]:
        render(a[1], a[2])
    elif a[:1] == ["--from-index"]:
        extract_from_index(); build(False)
    elif a[:1] == ["--check"]:
        sys.exit(1 if validate() else 0)
    else:
        bad = validate()
        build("--offline" in a)
        if bad:
            sys.exit("model check found %d error(s): the models above have broken topology" % bad)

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

Elevators are listed in ELEVATORS below; each needs src/models/<id>.json. An optional
src/glossary/<id>.json ({"terms": {TERM: {d, loc?, m?}}, "labels": {sheet: [[x, y, w, h, TERM], ...]}},
coordinates at 300 dpi) gives the hover descriptions for acronyms on the sheets.
"""
import base64, glob, json, os, subprocess, sys, tempfile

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

ELEVATORS = {
    "400a": {"name": "400A", "sub": "Miconic TX · print S44100160", "titles": TITLES_400A, "colors": None},
    "3300": {"name": "3300", "sub": "LDU · print S41326406", "titles": TITLES_3300, "colors": 16},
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

def build(offline):
    html = open(os.path.join(ROOT, "src", "app.html")).read()
    def write(path, data):
        out = html.replace("/*__ELEVATORS__*/null", json.dumps(data, separators=(",", ":")))
        open(path, "w").write(out)
        print(path, "%.1f MB" % (os.path.getsize(path) / 1e6))
    write(os.path.join(ROOT, "index.html"), elevator_data(False))
    if offline:
        os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
        write(os.path.join(ROOT, "dist", "safety-circuit-trainer-offline.html"), elevator_data(True))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["render"]:
        render(a[1], a[2])
    elif a[:1] == ["--from-index"]:
        extract_from_index(); build(False)
    else:
        build("--offline" in a)

#!/usr/bin/env python3
"""Build the single-file trainer: renders every sheet of the print and inlines
model + images into dist/safety-circuit-trainer.html.

Usage: python3 build.py path/to/S44100160.pdf   render the sheets from the print, then build
       python3 build.py                         rebuild from the sheets/ folder already rendered
       python3 build.py --from-index            pull the sheets out of the current index.html first
"""
import base64, json, os, subprocess, sys, tempfile, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
TITLES = {1: "Control cabinet overview", 2: "Car wiring overview", 3: "Power distribution", 4: "Extras overview",
          5: "Power supply fusing", 6: "24V distribution", 7: "Door locks", 8: "Safety circuit", 9: "Processor I/O",
          10: "Processor I/O", 11: "Processor I/O", 12: "Brake", 13: "VF33 BR/PMS 420 machine",
          14: "VF44 BR/PMS 420 machine", 15: "Misc. (ACUM)", 16: "Lighting", 17: "Twisted pair/spares",
          18: "Lift LON bus", 19: "Door operator", 20: "Cab I/O/SRM", 21: "Cab fixtures", 22: "Cab I/O optional",
          23: "Lift I/O optional", 24: "Lift fixtures", 25: "Group LON", 26: "Group I/O", 27: "Group I/O optional",
          28: "Group I/O optional 2nd car", 29: "Group fixtures", 30: "Status panel", 31: "RS485 group bus",
          32: "Wiring hints", 33: "HIOMRL board addresses", 34: "Wiring hints LON bus", 35: "Local code I/O",
          36: "EMP panel", 37: "Legend", 38: "Legend", 39: "Legend", 40: "Legend"}

def extract_from_index(sheets_dir):
    """Recover the rendered sheets from a built index.html (no PDF needed)."""
    h = open(os.path.join(ROOT, "index.html")).read()
    i = h.index("const SHEETS = ") + len("const SHEETS = ")
    sheets, _ = json.JSONDecoder().raw_decode(h[i:])
    for n, uri in sheets.items():
        open(os.path.join(sheets_dir, "sheet%02d.png" % int(n)), "wb").write(base64.b64decode(uri.split(",", 1)[1]))

def main(pdf):
    sheets_dir = os.path.join(ROOT, "sheets")
    os.makedirs(sheets_dir, exist_ok=True)
    if pdf == "--from-index":
        extract_from_index(sheets_dir)
    elif pdf:
        render(pdf, sheets_dir)
    if not glob.glob(os.path.join(sheets_dir, "sheet*.png")):
        sys.exit("No rendered sheets. Pass the print PDF, or --from-index to reuse the sheets in index.html.")
    build(sheets_dir)

def render(pdf, sheets_dir):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", "200", "-gray", "-png", pdf, os.path.join(td, "s")], check=True)
        for f in sorted(glob.glob(os.path.join(td, "s-*.png"))):
            n = int(f.rsplit("-", 1)[1].split(".")[0])
            Image.open(f).convert("L").quantize(colors=8).save(os.path.join(sheets_dir, "sheet%02d.png" % n), optimize=True)

def build(sheets_dir):
    sheets = {}
    for f in sorted(glob.glob(os.path.join(sheets_dir, "sheet*.png"))):
        n = int(os.path.basename(f)[5:7])
        sheets[n] = "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode()
    model = json.load(open(os.path.join(ROOT, "src", "model.json")))
    html = open(os.path.join(ROOT, "src", "app.html")).read()
    html = html.replace("/*__MODEL__*/null", json.dumps(model, separators=(",", ":")))
    html = html.replace("/*__SHEETS__*/null", json.dumps(sheets))
    html = html.replace("/*__TITLES__*/null", json.dumps(TITLES))
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", "safety-circuit-trainer.html")
    open(out, "w").write(html)
    print(out, "%.1f MB" % (os.path.getsize(out) / 1e6), len(sheets), "sheets")
    # artifact variant: the host supplies doctype/html/head/body and the viewport meta
    art = html
    for t in ['<!doctype html>\n', '<html lang="en">\n', '<head>\n', '</head>\n', '<body>\n', '</body>\n', '</html>\n']:
        art = art.replace(t, '', 1)
    art = "\n".join(l for l in art.split("\n") if not l.startswith(('<meta charset', '<meta name="viewport"', '<meta name="apple-mobile')))
    open(os.path.join(ROOT, "dist", "safety-trainer-artifact.html"), "w").write(art)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

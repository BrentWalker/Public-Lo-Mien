"""Scan Mutopia .ly sources for pieces and their header metadata."""
import json, os, re, sys

root = sys.argv[1]
out = sys.argv[2]
FIELDS = ["title", "mutopiatitle", "composer", "mutopiacomposer", "style", "license",
          "mutopiainstrument", "instrument", "date", "opus", "maintainer", "footer", "copyright"]

def field(text, name):
    m = re.search(r'(?<![a-zA-Z])' + name + r'\s*=\s*"((?:[^"\\]|\\.)*)"', text)
    return m.group(1).strip() if m else ""

pieces = []
for d, _, files in os.walk(root):
    for f in files:
        if not f.endswith(".ly"):
            continue
        p = os.path.join(d, f)
        try:
            t = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if "mutopiacomposer" not in t and "Mutopia-" not in t:
            continue
        rec = {k: field(t, k) for k in FIELDS}
        m = re.search(r'Mutopia-(\d{4}/\d\d/\d\d-\d+)', t)
        rec["mutopia_id"] = m.group(1) if m else ""
        rec["has_midi_block"] = "\\midi" in t
        rec["path"] = os.path.relpath(p, root)
        rec["version"] = (re.search(r'\\version\s+"([\d.]+)"', t) or [None, ""])[1]
        pieces.append(rec)

json.dump(pieces, open(out, "w"), indent=1)
print(len(pieces), "pieces")

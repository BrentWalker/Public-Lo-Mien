"""Compile Mutopia .ly pieces to MIDI with LilyPond (convert-ly first for old syntax)."""
import json, os, shutil, subprocess, sys, tempfile, glob
from concurrent.futures import ThreadPoolExecutor

import lilypond
LY = str(lilypond.executable())
CONVERT = os.path.join(os.path.dirname(LY), "convert-ly")

root, pieces_json, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
os.makedirs(outdir, exist_ok=True)
pieces = [p for p in json.load(open(pieces_json)) if p["has_midi_block"]]
if limit:
    pieces = pieces[:limit]

def run(p):
    key = p["path"].replace("/", "__")[:-3]
    done = sorted(glob.glob(os.path.join(outdir, key + "*.mid")))
    if done:
        return p["path"], [os.path.basename(x) for x in done], "cached"
    src_dir = os.path.join(root, os.path.dirname(p["path"]))
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "w")
        shutil.copytree(src_dir, work)
        main = os.path.join(work, os.path.basename(p["path"]))
        for f in glob.glob(os.path.join(work, "*.ly*")) + glob.glob(os.path.join(work, "*.i*ly")):
            subprocess.run([CONVERT, "-e", "-q", f], capture_output=True, timeout=120)
        r = subprocess.run([LY, "-dno-print-pages", "-dmidi-extension=mid", "--loglevel=ERROR",
                            "-o", os.path.join(tmp, "out"), main],
                           capture_output=True, text=True, timeout=300, cwd=work)
        mids = sorted(glob.glob(os.path.join(tmp, "out*.mid")))
        names = []
        for i, m in enumerate(mids):
            name = f"{key}{'' if i == 0 else '-' + str(i)}.mid"
            shutil.copy(m, os.path.join(outdir, name))
            names.append(name)
        return p["path"], names, "" if names else r.stderr[-300:]

results = {}
with ThreadPoolExecutor(max_workers=2) as ex:
    def safe(p):
        try:
            return run(p)
        except Exception as e:
            return p["path"], [], repr(e)[:300]
    for path, names, err in ex.map(safe, pieces):
        results[path] = {"midis": names, "err": err if not names else ""}
json.dump(results, open(os.path.join(outdir, "_compile_results.json"), "w"), indent=1)
ok = sum(1 for v in results.values() if v["midis"])
print(f"{ok}/{len(results)} compiled")

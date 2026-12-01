"""Public Lo Mien: index music21's built-in public domain corpus by key, scale and genre,
export full-piece MIDI plus 4 and 8 bar phrases."""
import json, os, signal, sys, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

warnings.filterwarnings("ignore")
from music21 import corpus, converter, stream, environment

OUT = sys.argv[1]
MAX_PHRASES = 4  # per length, per piece
MAX_PER_OPUS = 80  # tunes per multi-tune folk file

GENRE = {
    "bach": ("Baroque", "Bach chorales and works"), "handel": ("Baroque", ""), "corelli": ("Baroque", ""),
    "cpebach": ("Baroque", ""), "monteverdi": ("Renaissance", "Madrigal"), "palestrina": ("Renaissance", "Sacred choral"),
    "josquin": ("Renaissance", "Sacred choral"), "lusitano": ("Renaissance", "Sacred choral"),
    "luca": ("Renaissance", ""), "trecento": ("Medieval", "Trecento"), "ciconia": ("Medieval", "Trecento"),
    "mozart": ("Classical", ""), "haydn": ("Classical", ""), "beethoven": ("Classical", ""),
    "schumann_robert": ("Romantic", ""), "schumann_clara": ("Romantic", ""), "chopin": ("Romantic", ""),
    "schubert": ("Romantic", ""), "weber": ("Romantic", ""), "verdi": ("Romantic", "Opera"), "beach": ("Romantic", ""),
    "ryansMammoth": ("Folk", "American and Celtic fiddle tunes"), "oneills1850": ("Folk", "Irish fiddle tunes"),
    "airdsAirs": ("Folk", "Scottish airs"), "nottingham-dataset": ("Folk", "English and American folk dance tunes"),
    "essenFolksong": ("Folk", "European folk songs"), "miscFolk": ("Folk", ""),
    "joplin": ("Ragtime", ""), "leadSheet": ("Ragtime / Popular", "Early 1900s lead sheet"),
    "johnson_j_r": ("Spiritual / Song", ""), "liliuokalani": ("Hawaiian Song", ""),
}
# skipped: schoenberg, webern (20th century, rights unclear), demos, theoryExercises

class Timeout(Exception):
    pass

def _alarm(*_):
    raise Timeout()

def analyze(s):
    k = s.analyze("key")
    return {"key": f"{k.tonic.name} {k.mode}", "tonic": k.tonic.name, "mode": k.mode,
            "confidence": round(float(k.correlationCoefficient), 3)}

def ts_of(s):
    t = s.recurse().getElementsByClass("TimeSignature").first()
    return t.ratioString if t else ""

def tempo_of(s):
    t = s.recurse().getElementsByClass("MetronomeMark").first()
    return round(t.number) if t and t.number else None

def write_midi(s, path):
    s.write("midi", fp=path)

def process(path):
    signal.signal(signal.SIGALRM, _alarm)
    errs = []
    rel = path.split("/corpus/")[1]
    src = rel.split("/")[0]
    genre, sub = GENRE[src]
    recs = []
    try:
        signal.alarm(120)
        obj = converter.parse(path)
        signal.alarm(0)
    except Exception as e:
        signal.alarm(0)
        return rel, recs, "parse: " + repr(e)[:150]
    scores = list(obj.scores) if isinstance(obj, stream.Opus) else [obj]
    for si, sc in enumerate(scores[:MAX_PER_OPUS]):
      try:
        signal.alarm(40)
        if True:
            if not sc.recurse().notes:
                continue
            title = (sc.metadata.title if sc.metadata and sc.metadata.title else os.path.basename(rel).rsplit(".", 1)[0])
            composer = (sc.metadata.composer if sc.metadata and sc.metadata.composer else "Traditional" if genre == "Folk" else src)
            base = rel.rsplit(".", 1)[0].replace("/", "__") + (f"_{si}" if len(scores) > 1 else "")
            parts = len(sc.parts) if sc.parts else 1
            first = sc.parts[0] if sc.parts else sc
            bars = len(first.getElementsByClass("Measure"))
            full = {"id": base, "kind": "full", "title": title, "composer": composer, "genre": genre,
                    "subgenre": sub, "source": "music21 corpus / " + src,
                    "license": "Public domain work (music21 corpus encoding, BSD)",
                    "parts": parts, "texture": "melody" if parts == 1 else "harmony", "bars": bars,
                    "time_sig": ts_of(sc), "tempo": tempo_of(sc), "file": f"full/{base}.mid"}
            full.update(analyze(sc))
            write_midi(sc, os.path.join(OUT, full["file"]))
            recs.append(full)
            for length in (8, 4):
                n = 0
                for start in range(1, bars - length + 2, length):
                    if n >= MAX_PHRASES:
                        break
                    ph = sc.measures(start, start + length - 1)
                    if len(ph.recurse().notes) < 4:
                        continue
                    pid = f"{base}_b{start}-{start+length-1}"
                    r = dict(full, id=pid, kind=f"phrase{length}", bars=length, file=f"phrase{length}/{pid}.mid",
                             parent=base, bar_range=[start, start + length - 1])
                    r.update(analyze(ph))
                    write_midi(ph, os.path.join(OUT, r["file"]))
                    recs.append(r)
                    n += 1
      except Exception as e:
        errs.append(f"{si}: {type(e).__name__}")
      finally:
        signal.alarm(0)
    return rel, recs, "; ".join(errs[:5]) + (f" (+{len(errs)-5})" if len(errs) > 5 else "")

if __name__ == "__main__":
    for d in ("full", "phrase8", "phrase4"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    paths = [str(p) for p in corpus.getPaths() if str(p).split("/corpus/")[1].split("/")[0] in GENRE]
    if len(sys.argv) > 2:
        paths = paths[: int(sys.argv[2])]
    index, errors = [], {}
    with ProcessPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(process, p) for p in paths]
        for i, f in enumerate(as_completed(futs)):
            rel, recs, err = f.result()
            index.extend(recs)
            if err:
                errors[rel] = err
            if i % 200 == 0:
                print(i, len(index), flush=True)
    json.dump(index, open(os.path.join(OUT, "index.json"), "w"))
    json.dump(errors, open(os.path.join(OUT, "errors.json"), "w"), indent=1)
    print("files", len(paths), "entries", len(index), "errors", len(errors))

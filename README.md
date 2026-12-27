# Public Lo Mien

Public Lo Mien is a BeatSmith utility that lives in the Forge (subscription). It finds free-to-use MIDI, audio and video by key, scale, genre or vibe. You drag the results into the app that uses them:

| Bowl | Color (ES palette) | Results | Drops into |
| --- | --- | --- | --- |
| MIDI | Water #7EB3D2 | Full pieces, 8 bar and 4 bar phrases | MPS-16 |
| Audio | Fire #DC7B78 | Chopped loops and one-shots | Smelter |
| Video | Earth #7C5D48 | Short clips | VBM-16 |

Backgrounds and text use ink #313043, slate #424C60, purple #57556F and white. Air #ADCFDE is the chopsticks and secondary text. No emoji anywhere: icons are drawn SVG.

## Links

- Live web version (GitHub Pages): https://brentwalker.github.io/public-lo-mien/
- Working web prototype in Claude: https://claude.ai/artifact/5RCBfUZVvVJMdnjzFVxTBG
- Design canvas (approved layout E, two screens): https://claude.ai/artifact/Wv9RiGZiCJsBMN86PV3ZGQ
- Plan doc (modes, sources, license rules, roadmap): https://claude.ai/artifact/9w5eW7rj9G1HgpJaJowMGv

## What's in this repo

```
index.html                      The app (single file, served by GitHub Pages)
manifest.webmanifest            Home screen app settings (name, colors, icons)
icons/                          App icon: icon.svg is the source, PNGs are rendered from it
prototype/template.html         Same app with a __DATA__ placeholder (readable source)
scripts/build_index.py          Builds the MIDI index from the music21 corpus
scripts/scan_mutopia.py         Reads Mutopia metadata (titles, styles, licenses)
scripts/compile_mutopia.py      Turns Mutopia LilyPond sources into MIDI (see warning)
data/index.json                 Full MIDI index, 39,117 entries
data/errors.json                Tunes the indexer skipped (902 files, mostly bad repeats)
data/midi_data.json             The 2,138-file slice baked into the prototype
```

## Approved layout (option E)

1. **Top:** the three bowls on a carousel (like a lazy susan or food-o-mat), seen from a 3/4 top-down angle. No machinery shows. The selected bowl is centered with chopsticks. The other two are big and run off the screen edges. Swipe or tap to switch.
2. **Menu tabs** under the bowls. Each pick you tap is written onto the order ticket.
   - MIDI: Key, Scale, Genre, Length, Type (melody or harmony)
   - Audio: Key, BPM, Genre, Era, Type (loop or one-shot), Sound
   - Video: Era, Subject, Motion, Color, Length
3. **Chef's Special** (random order) and **Special request** (typed order).
4. **Order ticket** with Place Order.
5. **Searching animation (the only motion):** the bowl stirs and the chopsticks lift a strand of noodles, looping until results are ready.
6. **Order up:** the ticket folds to one line with Edit order, and results populate below the bowl. Each row has preview, key badge and drag (save in the web version).

## MIDI index format (data/index.json)

One object per file:

| Field | Example | Notes |
| --- | --- | --- |
| id | ryansMammoth__johnnyFillUpTheBowl | Unique |
| kind | full, phrase8, phrase4 | Phrases are cut on bar lines, max 4 per length per piece |
| parent | (id of full piece) | Phrases only |
| bar_range | [9, 16] | Phrases only |
| title, composer | | Folk tunes use "Traditional" |
| genre, subgenre | Folk / Irish fiddle tunes | From the source collection |
| key, tonic, mode | "A minor", "A", "minor" | Krumhansl key detection (music21). Flats are written B-, E- etc.; show them as Bb, Eb |
| confidence | 0.962 | Key detection correlation |
| texture | melody or harmony | 1 part = melody |
| parts, bars, time_sig, tempo | | tempo is null for most |
| license | Public domain work (music21 corpus encoding, BSD) | |
| file | phrase8/xxx.mid | Path inside the library zip |

Counts: 7,322 full pieces, 12,790 eight-bar and 19,005 four-bar phrases. Genres: Folk 5,274 pieces, Renaissance 1,446, Baroque 435, Medieval 104, plus a few Classical, Romantic, Ragtime, Spiritual and Hawaiian.

## How the prototype works

- One HTML file, no build step, no server. The MIDI slice is embedded as base64 JSON.
- Search is a plain filter on the embedded data. Enharmonic keys match (C# finds Db).
- Preview: a small MIDI reader plus a WebAudio triangle synth (first 30 seconds).
- Save uses the Claude downloads capability inside Claude, and a normal download link everywhere else (GitHub Pages).
- Audio and Video bowls have full menus but return "Kitchen is still prepping": there is no data for them yet.

## Rebuilding the index

```
pip install music21
python3 scripts/build_index.py out_folder
```

About 30 minutes on 2 cores. `MAX_PER_OPUS` (80) and `MAX_PHRASES` (4) at the top of the script control size.

## Mutopia (not in the index yet)

Mutopia has 2,192 more pieces with clear licenses (1,125 public domain, the rest Creative Commons). That would fill out Classical, Romantic, ragtime and hymns. Their sources are on GitHub: https://github.com/MutopiaProject/MutopiaProject

**Warning:** compile_mutopia.py runs LilyPond on downloaded .ly files, and those files can contain embedded Scheme code. Only run it in a throwaway sandbox or VM. The safer route is downloading Mutopia's ready-made MIDI files from https://www.mutopiaproject.org

License rule from Brent: keep it simple. Public domain, CC0 and BeatSmith-made only. **No CC BY-SA.** Filter Mutopia to "Public Domain" (and CC BY only if we add a credit line).

## Open work

1. Mode detection (Dorian, Mixolydian and so on) so folk tunes aren't forced into major or minor
2. Full 39k library served from the Forge instead of embedded
3. BeatSmith-made MIDI packs for trap, boom bap, lo-fi and R&B in every key
4. Audio bowl: pre-1926 78rpm records (US public domain), Musopen, Freesound CC0, NASA. Chop to loops and one-shots, tag key and BPM
5. Video bowl: Prelinger Archives, pre-1931 silent films, NASA and NOAA. Cut at scene changes, tag era, subject, motion, color
6. iOS version with real drag and drop into MPS-16, Smelter and VBM-16

## Updating the app

Edit `prototype/template.html`, then rebuild `index.html` by putting `data/midi_data.json` where `__DATA__` is (write every `</` as `<\/`).
The full library of 39,117 MIDI files is kept out of the repo; rebuild it with `scripts/build_index.py`.

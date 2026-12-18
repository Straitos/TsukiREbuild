#!/usr/bin/env python3
"""build_ar.py [source] [text] [tables] [ui] [img] [movie] [fonts]: the Arabic translation -> web/assets/ar, for the language switch.

The translation is «أميرة القمر», by the Arabic team فريق الحلم المتجدد (etrdream.com). It came (2026-12-17) as a patch for the port's Windows app:
a zip laid over the app's folder (resources/www), with a language folder of its own (resources/www/assets/ar), the app's scripts with Arabic added
to them (carried into web/app by hand: lang.js AR, RTL), the faces the config offers for the story (resources/www/fonts/arabic) and the app's
wrapper. Only the language is taken from it. The source is the unpacked zip (default ~/Downloads/tsukire-pc-port/ar-patch-source); nothing in it
is run.

The translation is of the English's kind: it plays the English scripts (languages.js "scripts": "en"), its lines numbered as the port's, so a save
goes between the two as it stands. It is the whole game. Its lines are not broken in rows: the story box sets them right to left and breaks them
itself (style.css html.ar).

  ar/text.json            every line, theirs as they are
  ar/system.json          the system's words and the scenes' names on a save (laid over the shared table: vm.js init); only `messages` and `saves`
  ar/flowchart.json, ar/gallery.json   the port's own tables with their words laid in (titles, notes, music credits, the endings' names). Theirs
                          are whole copies of the port's from 2026-11-21: taken whole, they would put back what has changed in the port since. Any
                          difference that is not a string where the port has one stops the build.
  ar/images.json          the sizes of the pictures they redrew with other measures (laid over the shared table)
  ar/ui/...               the interface art they redrew (title, menu, save, config, gallery, the start-up notices)
  ar/img/...              the story's pictures with words on them (the lecture boards, signs)
  ar/movie/...            their chapter titles, the prologue, both openings and the three endings, all with Arabic words (AV1)
  ar/fonts/...            the faces (SIL OFL 1.1, the licence beside each): Amiri for the story, Noto Sans Arabic for the interface, Aref Ruqaa for
                          the chapters' names, and the five more the config offers for the story (typography.js): Noto Naskh Arabic, IBM Plex Sans
                          Arabic, Noto Sans Arabic (its static cut), Tajawal, Cairo
  ar/index.json           the list of all of it, which app/js/lang.js reads

Run build_langpacks.py ar after it (the apps' packs). Standard library only.
"""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "web" / "assets"
OUT = ASSETS / "ar"
SOURCE = Path.home() / "Downloads" / "tsukire-pc-port" / "ar-patch-source"

# The faces: (their file, under resources/www, -> the file under ar/fonts). Their copy of Amiri as a TrueType file is not here: the story's Amiri
# is the woff2 pair beside it.
FONTS = {
    "assets/ar/fonts/Amiri-Regular.woff2": "Amiri-Regular.woff2",
    "assets/ar/fonts/Amiri-Bold.woff2": "Amiri-Bold.woff2",
    "assets/ar/fonts/Amiri-OFL.txt": "Amiri-OFL.txt",
    "assets/ar/fonts/NotoSansArabic-Variable.woff2": "NotoSansArabic-Variable.woff2",
    "assets/ar/fonts/NotoSansArabic-OFL.txt": "NotoSansArabic-OFL.txt",
    "assets/ar/fonts/ArefRuqaa-Regular.woff2": "ArefRuqaa-Regular.woff2",
    "assets/ar/fonts/ArefRuqaa-OFL.txt": "ArefRuqaa-OFL.txt",
    "fonts/arabic/notonaskharabic/Regular.ttf": "NotoNaskhArabic-Regular.ttf",
    "fonts/arabic/notonaskharabic/OFL.txt": "NotoNaskhArabic-OFL.txt",
    "fonts/arabic/ibmplexsansarabic/Regular.ttf": "IBMPlexSansArabic-Regular.ttf",
    "fonts/arabic/ibmplexsansarabic/OFL.txt": "IBMPlexSansArabic-OFL.txt",
    "fonts/arabic/notosansarabic/Regular.ttf": "NotoSansArabic-Regular.ttf",
    "fonts/arabic/tajawal/Regular.ttf": "Tajawal-Regular.ttf",
    "fonts/arabic/tajawal/OFL.txt": "Tajawal-OFL.txt",
    "fonts/arabic/cairo/Regular.ttf": "Cairo-Regular.ttf",
    "fonts/arabic/cairo/OFL.txt": "Cairo-OFL.txt",
}


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def dump(value, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, separators=(",", ":"))


def theirs(source):
    return source / "resources" / "www" / "assets" / "ar"


def build_text(source):
    text, english = load(theirs(source) / "text.json"), load(ASSETS / "text.json")
    if not isinstance(text, list) or len(text) != len(english) or not all(isinstance(t, str) for t in text):
        raise SystemExit(f"text.json: not a line for each of the port's {len(english)}")
    dump(text, OUT / "text.json")
    arabic = sum(1 for t in text if any("؀" <= c <= "ۿ" for c in t))
    print(f"text: {len(text)} lines, {arabic} in Arabic")


def lay_words(mine, table, path=""):
    """The port's table `mine` with the strings of `table` (theirs) in place of its own, where the two are the same table otherwise."""
    if isinstance(mine, dict) and isinstance(table, dict):
        if set(mine) != set(table):
            raise SystemExit(f"{path or '/'}: not the port's table ({sorted(set(mine) ^ set(table))[:5]})")
        return {k: lay_words(mine[k], table[k], f"{path}/{k}") for k in mine}
    if isinstance(mine, list) and isinstance(table, list):
        if len(mine) != len(table):
            raise SystemExit(f"{path}: {len(table)} entries where the port has {len(mine)}")
        return [lay_words(a, b, f"{path}[{i}]") for i, (a, b) in enumerate(zip(mine, table))]
    if isinstance(mine, str) and isinstance(table, str):
        return table
    if mine != table:
        raise SystemExit(f"{path}: {table!r} where the port has {mine!r}")
    return mine


def build_tables(source):
    ar = theirs(source)
    system, shared = load(ar / "system.json"), load(ASSETS / "system.json")
    words = {}
    for key in ("messages", "saves"):
        if set(system[key]) != set(shared[key]):
            raise SystemExit(f"system.json: {key} is not the port's table")
        words[key] = lay_words(shared[key], system[key], f"system.json/{key}")
    extra = set(system) - {"messages", "saves"}
    if extra:
        raise SystemExit(f"system.json: parts the build does not take: {sorted(extra)}")
    dump(words, OUT / "system.json")
    for name in ("flowchart.json", "gallery.json"):
        dump(lay_words(load(ASSETS / name), load(ar / name), name), OUT / name)
    sizes, shared_sizes = load(ar / "images.json"), load(ASSETS / "images.json")
    for k in sizes:
        if k not in shared_sizes:
            raise SystemExit(f"images.json: {k}, a picture the game does not have")
    dump(sizes, OUT / "images.json")
    print(f"tables: system.json, flowchart.json, gallery.json, images.json ({len(sizes)} sizes)")


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def build_media(kind, source):
    """ui/, img/ or movie/: their files that are not the shared ones."""
    folder = theirs(source) / kind
    shutil.rmtree(OUT / kind, ignore_errors=True)
    n = size = 0
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.name.startswith("."):
            continue
        rel = path.relative_to(folder)
        shared = ASSETS / kind / rel
        if not shared.exists():
            raise SystemExit(f"{kind}/{rel}: a file the game does not have")
        if md5(path) == md5(shared):
            continue
        (OUT / kind / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, OUT / kind / rel)
        n += 1
        size += path.stat().st_size
    print(f"{kind}: {n} files, {size / 1e6:.1f} MB")


def build_fonts(source):
    www = source / "resources" / "www"
    shutil.rmtree(OUT / "fonts", ignore_errors=True)
    (OUT / "fonts").mkdir(parents=True)
    size = 0
    for src, dst in FONTS.items():
        if not (www / src).exists():
            raise SystemExit(f"fonts: {src} is not in the patch")
        shutil.copyfile(www / src, OUT / "fonts" / dst)
        size += (www / src).stat().st_size
    print(f"fonts: {len(FONTS)} files, {size / 1e6:.1f} MB")


def build_index():
    files = sorted(str(p.relative_to(OUT)).replace(os.sep, "/") for p in OUT.rglob("*")
                   if p.is_file() and p.name != "index.json" and not p.name.startswith(".") and "pack" not in p.relative_to(OUT).parts)
    dump({"files": files}, OUT / "index.json")
    size = sum((OUT / f).stat().st_size for f in files)
    print(f"index.json: {len(files)} files, {size / 1e6:.1f} MB")


def main():
    args = sys.argv[1:]
    source = SOURCE
    if args and os.path.isdir(args[0]):
        source = Path(args.pop(0))
    steps = args or ["text", "tables", "ui", "img", "movie", "fonts"]
    OUT.mkdir(parents=True, exist_ok=True)
    if "text" in steps:
        build_text(source)
    if "tables" in steps:
        build_tables(source)
    for kind in ("ui", "img", "movie"):
        if kind in steps:
            build_media(kind, source)
    if "fonts" in steps:
        build_fonts(source)
    build_index()


if __name__ == "__main__":
    main()

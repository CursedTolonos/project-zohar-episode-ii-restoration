"""Builds the Episode II restoration from the user's own US and Japanese discs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import scene
import title as title_mark

here = Path(__file__).resolve().parent
suffix = ".exe" if os.name == "nt" else ""

# part: (description, movies {name: pictures}, whole files, single pictures {US place: Japanese place})
PARTS = {
    "pistol": ("Albedo's pistol scene", {"s031800": 3701}, [], {}),
    "labels": ("original item, robot and bottle labels", {},
               [f"matumoto/Item001.{e}" for e in ("pxy", "txy")] +
               [f"model/char/citizen/robo0{n}.{e}" for n in range(3) for e in ("pxy", "txy")],
               {"model/map/E2_MIL07.txy#0/106.png": "model/map/E2_MIL07.txy#0/122.png",
                "model/map/E2_MIL07.txy#0/75.png": "model/map/E2_MIL07.txy#0/91.png",
                "model/map/E2_MIL07.txy#0/80.png": "model/map/E2_MIL07.txy#0/88.png"}),
    "duel": ("Jin and Margulis duel with the original wall sign",
             {"s080810": 9657, "s080830": 1365},
             ["model/map/E2_RAV13.pxy", "model/map/E2_RAV13.txy", "yamamoto/map/RAV_B05.pxy", "yamamoto/map/RAV_B05.txy"], {}),
}

toolnames = ("zconv" + suffix, "zmod" + suffix)
tool_label = "Folder containing " + " and ".join(toolnames)
PACKS = ("main.zpk", "disc1.zpk", "disc2.zpk")
RELEASES = {"us": ("US", "SLUS-20892 and SLUS-21133"), "jp": ("Japanese", "SLPS-25368 and SLPS-25369")}

def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def find_tools(folder):
    dirs = [folder, folder / "bin", folder / "Contents/MacOS", folder / "Contents/Resources"]
    if sys.platform == "darwin":
        dirs.extend(sorted(folder.glob("*.app/Contents/MacOS")))
    for d in dirs:
        pair = tuple(d / name for name in toolnames)
        if all(p.is_file() for p in pair):
            if not all(os.access(p, os.X_OK) for p in pair):
                raise ValueError(f"Check executable permissions on the tools in {d}")
            return pair
    raise ValueError("Choose the " + tool_label[0].lower() + tool_label[1:])

def environment():
    env = os.environ.copy()
    if getattr(sys, "frozen", False) and sys.platform.startswith("linux"):
        env.pop("LD_LIBRARY_PATH", None)
        if "LD_LIBRARY_PATH_ORIG" in env:
            env["LD_LIBRARY_PATH"] = env["LD_LIBRARY_PATH_ORIG"]
    return env

def game_copy(paths, region):
    """What the user chose for one game: the folder of a converted copy, or its two disc images."""
    name, serials = RELEASES[region]
    paths = [Path(p).expanduser().resolve() for p in paths]
    for path in paths:
        if not path.exists():
            raise ValueError(f"Missing {name} game file: {path}")
    if len(paths) == 1:
        folder = paths[0] if paths[0].is_dir() else paths[0].parent
        if paths[0].is_dir() or paths[0].suffix.lower() == ".zpk":
            if all((folder / p).is_file() for p in PACKS):
                return folder, []
            if paths[0].suffix.lower() == ".zpk" or any((folder / p).is_file() for p in PACKS):
                raise ValueError(f"The converted {name} game needs main.zpk, disc1.zpk and disc2.zpk in one folder: {folder}")
            paths = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".iso")
    if len(paths) != 2 or any(p.suffix.lower() != ".iso" for p in paths) or paths[0].samefile(paths[1]):
        raise ValueError(f"Choose both {name} disc images ({serials}) or the folder of the converted game.")
    return None, paths

def build(argv=None, report=lambda message, fraction=None: None):
    parser = argparse.ArgumentParser(description=__doc__, epilog="Created by CursedTolonos")
    parser.add_argument("--tools", required=True, help="folder with zconv and zmod")
    parser.add_argument("--us", required=True, nargs="+", help="the two US disc images, or the folder of the converted game")
    parser.add_argument("--jp", required=True, nargs="+", help="the two Japanese disc images, or the folder of the converted game")
    parser.add_argument("--output", default="episode2-restoration.zpk")
    parser.add_argument("--original-audio", action="store_true", help="keep the US sound of the pistol scene")
    parser.add_argument("--no-title-mark", action="store_true", help="leave the title screen as it is")
    for name in PARTS:
        parser.add_argument("--skip-" + name, action="store_true", help="leave out: " + PARTS[name][0])
    parser.add_argument("--write-checks", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    conv, mod = find_tools(Path(args.tools).expanduser().resolve())
    parts = [p for p in PARTS if not getattr(args, "skip_" + p)]
    if not parts:
        raise ValueError("Select at least one restoration option.")
    output = Path(args.output).expanduser().resolve()
    if output.suffix.lower() != ".zpk":
        raise ValueError("Output must end in .zpk")
    if output.exists():
        raise ValueError(f"{output} already exists. Move it before building again.")
    copies = {region: game_copy(getattr(args, region), region) for region in RELEASES}
    if copies["us"] == copies["jp"]:
        raise ValueError("Choose two different game copies, one US and one Japanese.")
    output.parent.mkdir(parents=True, exist_ok=True)
    checkfile = here / "checks.json"
    checks = {} if args.write_checks else json.loads(checkfile.read_text())

    def run(*cmd):
        done = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf8", errors="replace",
                              stdin=subprocess.DEVNULL, env=environment(),
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if done.returncode:
            raise ValueError(f"{Path(cmd[0]).stem} {cmd[1]} failed. " + (done.stdout + done.stderr)[-800:])
        return done.stdout

    # Every disc is identified before the first long conversion.
    for region, (folder, discs) in copies.items():
        name, serials = RELEASES[region]
        found = set()
        for disc in discs:
            report(f"Checking {disc.name}")
            for line in run(conv, "identify", disc).splitlines():
                if line.startswith("release:"):
                    found.add(line.split()[1])
        if discs and found != set(serials.split(" and ")):
            raise ValueError(f"These are not the two {name} discs ({serials}). Found: {', '.join(sorted(found)) or 'nothing known'}.")

    discs = sum(len(c[1]) for c in copies.values())
    movies = sum(len(PARTS[p][1]) for p in parts)
    total, done = 4 * discs + movies + 1, 0         # a conversion takes about as long as four movies
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        root = Path(temp)
        packs = {}
        for region, (folder, images) in copies.items():
            packs[region] = folder or root / (region + "-data")
            for number, disc in enumerate(images, 1):
                report(f"Converting {RELEASES[region][0]} disc {number} of 2. This can take several minutes.", done / total)
                run(conv, "convert", disc, packs[region])
                done += 4

        def known(region, key, target):
            """Compares one file of a game copy with its known hash."""
            found, hashes = digest(target), checks.setdefault(key, {})
            if args.write_checks:
                hashes[region] = found
            elif hashes.get(region) != found:
                raise ValueError(f"Wrong or unsupported {RELEASES[region][0]} edition at {key}")
            return target

        def entry(region, key):
            target = root / region / "entries" / key
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                run(conv, "entry", packs[region] / "main.zpk", key.replace("/", "\\"), target)
            return known(region, key, target)

        def form(region, pattern, *more):
            run(mod, "extract", root / region, pattern, *more, "--game", "x2", "--pack", packs[region] / "main.zpk",
                "--data-dir", root / "empty", "--quiet")

        tree = root / "mod"
        tree.mkdir()
        (tree / "mod.toml").write_text((here / "mod.toml").read_text(encoding="utf8").replace(
            "@PARTS@", "Restores " + ", ".join(PARTS[p][0] for p in parts) +
            ("" if args.no_title_mark else ". The title screen shows a Restored mark beside EPISODE II")), encoding="utf8")
        for part in parts:
            title, movies, files, pictures = PARTS[part]
            report("Restoring " + title, done / total)
            for key in files:
                entry("us", key)
                dest = tree / "files" / key
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(entry("jp", key), dest)
            for place, source in pictures.items():
                for region, picture in (("us", place), ("jp", source)):
                    entry(region, picture.split("#")[0])
                    if not (root / region / "textures" / picture).is_file():
                        form(region, picture.split("#")[0])
                dest = tree / "textures" / place
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(root / "jp" / "textures" / source, dest)
            for name, frames in movies.items():
                key = f"movie/{name}.sfd"
                raw = {}
                for region in packs:
                    form(region, key, "--raw")
                    raw[region] = known(region, key, root / region / "files" / key)
                us, jp = (root / r / "movies" / key / "movie.mkv" for r in ("us", "jp"))
                audio = scene.pcm(us)
                if name == "s031800" and not args.original_audio:
                    audio = scene.pistol_sound(audio, scene.pcm(jp), scene.surround(raw["us"]), scene.surround(raw["jp"]))
                scene.assemble(jp, audio, tree / "movies" / key / "movie.mkv", frames)
                done += 1
                report("Restoring " + title, done / total)
        if not args.no_title_mark:
            report("Marking the title screen")
            for key in title_mark.KEYS:
                dest = tree / "files" / key
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(title_mark.marked(entry("us", key).read_bytes()))
        report("Packing and checking the mod")
        result = root / "episode2-restoration.zpk"
        run(mod, "pack", tree, result, "--game", "x2")
        run(mod, "check", result, "--game", "x2", "--pack", packs["us"] / "main.zpk", "--data-dir", root / "empty")
        if args.write_checks:
            checkfile.write_text(json.dumps(checks, indent=1, sort_keys=True) + "\n")
        if output.exists():
            raise ValueError(f"{output} appeared during the build. Choose a new filename.")
        result.rename(output)
    return output

def command_line(argv=None):
    print("Episode II Restoration Builder by CursedTolonos", flush=True)
    last = None
    def report(message, fraction=None):
        nonlocal last
        if message != last:
            print(message, flush=True)
        last = message
    try:
        print("Ready:", build(argv, report))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Build failed: {error}")

if __name__ == "__main__":
    command_line()

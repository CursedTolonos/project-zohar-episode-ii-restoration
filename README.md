# Xenosaga Episode II — Japanese Scenes Restoration

Mod and builder by [CursedTolonos](https://github.com/CursedTolonos) for [Project Zohar](https://github.com/OpokXeno/project-zohar).

## Download v1.1.0

[![Download Episode-II-Builder.exe](https://img.shields.io/badge/Windows-64--bit-1264A3?style=for-the-badge)](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/download/v1.1.0/Episode-II-Builder.exe) [![Download Episode-II-Builder-Linux-x86_64.tar.gz](https://img.shields.io/badge/Linux-x86__64-23785B?style=for-the-badge)](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/download/v1.1.0/Episode-II-Builder-Linux-x86_64.tar.gz) [![Download Episode-II-Builder-macOS-untested.zip](https://img.shields.io/badge/macOS%2015%2B-Untested-925200?style=for-the-badge)](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/download/v1.1.0/Episode-II-Builder-macOS-untested.zip)

Brings back the Japanese version of the scenes and labels that were changed for the US release of Episode II. **English voices and subtitles stay enabled.**

Tested on Windows with Project Zohar 0.1.5 and Field Minimap. I haven't tested a full playthrough.

**Mac users:** The builder window opens on macOS 15 with both Apple Silicon and Intel, but I don't have a Mac to build the mod or play it on. If you try it, please [let me know how it went](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/issues) and include your macOS version and chip.

[Setup instructions](#choose-your-builder) · [Release history](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases) · [Report a problem](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/issues)

**No game assets or game images are provided.** This download includes no screenshots, disc images, cutscenes, audio, models, textures or prebuilt mod. The builder uses your own US and Japanese copies of Xenosaga Episode II. Your game data stays on your PC.

## What it restores

Choose any combination of these three parts.

- **Albedo's pistol scene.** In the Japanese version young Albedo shoots himself with a pistol to show that he can regenerate. The US version replaced the pistol with a blue energy orb. The mod brings back the Japanese picture along with the gunshot, the shell casing and the falling pistol, under the English voices. You can also keep the untouched US audio.
- **Original labels.** The US release blurred or removed the text on an item pickup and three robots and changed some of the bottle labels in a café. These use the Japanese textures again.
- **Jin and Margulis duel.** Both duel movies and the room itself show the original wall sign, which had its company logo removed for the US.

The Japanese video is copied without re-encoding, so there is no quality loss. The game draws its own English subtitles on top.

The builder also adds an optional **Restored mark**: a small "RESTORED" beside EPISODE II on the title screen of both discs, in the same lettering as EPISODE, so you can see at a glance that the mod is on. Nothing else on the title screen changes. Clear it if another mod changes the title screen, such as a translation.

## What stays the same

I compared the files of both versions, and the pistol scene is the only movie I found with censored content. Episode II was changed far less than Episode I. These differences keep their US presentation:

- Signs and menus translated into English, and the title and credits movies.
- The extra bosses added to the US release.
- Names and terms in the English script and voices.
- Small timing and effect differences in a few cutscenes.

Know of a change I missed? Please [open an issue](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/issues) and tell me where it happens.

## What you need

- [Project Zohar](https://github.com/OpokXeno/project-zohar/releases) for your operating system.
- Your **US copy** (SLUS-20892 and SLUS-21133) and your **Japanese copy** (SLPS-25368 and SLPS-25369), **both discs of each**. Use your own ISOs or the folder of a converted copy with `main.zpk`, `disc1.zpk` and `disc2.zpk`. Other editions may fail verification.
- About 3 GB of working space, plus about 5 GB for each ISO you need to convert.

If you already play Episode II in Project Zohar, your US game is already converted. Only the two Japanese ISOs are left to choose.

## Choose your builder

All three downloads below build the same v1.1.0 restoration.

### Windows 64-bit

Download [Episode-II-Builder.exe](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/download/v1.1.0/Episode-II-Builder.exe) and open it. Python is included.

### Linux x86_64

Download [the Linux builder](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/download/v1.1.0/Episode-II-Builder-Linux-x86_64.tar.gz) and extract it. Open a terminal in the extracted folder and run `./Episode-II-Builder`. If you get a permission error, run `chmod +x Episode-II-Builder` first.

I built a verified mod with it on Ubuntu 24.04 under WSL with Project Zohar 0.1.5. You'll need a graphical desktop with X11 or XWayland. Python is included.

### macOS 15 or newer (Apple Silicon and Intel) — untested

**I don't have a Mac to test this on.** I only know that the window opens on macOS 15, checked on GitHub's Apple Silicon and Intel machines. If you give it a try, please let me know your macOS version, which chip you have and whether it worked. If it stops, tell me where you got stuck.

1. Install the regular universal [Python 3.14 installer for macOS](https://www.python.org/downloads/macos/) with Tk included.
2. Download [the Mac builder](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/download/v1.1.0/Episode-II-Builder-macOS-untested.zip) and extract the whole ZIP. Keep the files together.
3. Double-click `Start.command`. The first launch needs an internet connection to install the Python packages in your user Library. The builder window will open once setup finishes.

## Build and install

1. Open the builder for your system as described above.
2. Select the Project Zohar folder containing `zconv` and `zmod` (`zconv.exe` and `zmod.exe` on Windows). On Mac, if the tools are inside the app, select the folder containing the app.
3. Select your US game and your Japanese game. Click **2 ISOs** and pick both discs together, or click **Folder** for a converted copy. If the builder found your installed US game, check the path.
4. Choose a new output file, such as `episode2-restoration.zpk`. Choose any combination of **Albedo's pistol scene**, **Original labels** and **Jin and Margulis duel**. Clear **Japanese sound effects in the pistol scene** for untouched US audio, and **Restored mark** to leave the title screen as it is.
5. Click **Build mod**. Once verification finishes, click **Open output folder**.
6. Close the game. Copy the generated `.zpk` into your Project Zohar user folder under `mods/x2`. Enable **Episode II - Japanese Scenes Restoration** in the mod list and start the US game. Keep only one version active.

Disable the mod to go back to the US presentation. If you rebuild, move the previous output first or choose a new filename.

Please share the builder link and keep the generated mod private. If something looks or sounds off, let me know which scene you were in, your Project Zohar version and whether you enabled the Japanese sound effects. Please leave game files out of bug reports.

[Release notes and SHA-256 checksums](https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/releases/tag/v1.1.0)

## Optional source build

On Windows with Python 3.14 installed, extract the source archive and run `Build.cmd`. It installs the pinned NumPy and PyAV packages in a local virtual environment and opens the builder window.

To build the standalone program yourself, run these commands from the extracted folder in PowerShell.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller==6.22.3
.\.venv\Scripts\python.exe -m PyInstaller --clean Episode-II-Builder.spec
```

The executable is written to `dist`. The release downloads are built from this source by [GitHub Actions](.github/workflows/release.yml). The builder verifies the files needed for your selection in each game copy against SHA-256 checksums. It also checks that every copied picture and the audio are intact, then runs `zmod check` before saving your mod.

For a command-line build, use `python build.py --help`. Omit individual parts with `--skip-pistol`, `--skip-labels` or `--skip-duel`. Keep at least one part selected. Use `--original-audio` for the untouched US audio in the pistol scene and `--no-title-mark` to leave the title screen as it is.

## Follow updates

Select **Watch → Custom → Releases** at the top of this repository to follow this mod. See also my [Episode I Restoration](https://github.com/CursedTolonos/project-zohar-episode-i-restoration) and the [Field Minimap for all three episodes](https://github.com/CursedTolonos/project-zohar-field-minimap).

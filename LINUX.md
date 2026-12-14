# Episode II Restoration Builder for Linux x86_64

Mod and builder by [CursedTolonos](https://github.com/CursedTolonos).

Built on Ubuntu 24.04. Use a graphical desktop with X11 or XWayland. Older distributions may lack the required glibc. No separate Python or Wine installation is needed.

1. Extract the archive and run ./Episode-II-Builder from that folder. If your file manager dropped execute permissions, run chmod +x Episode-II-Builder first.
2. Select the folder with the Linux zconv and zmod executables from https://github.com/OpokXeno/project-zohar/releases.
3. Choose your US game (SLUS-20892 and SLUS-21133) and Japanese game (SLPS-25368 and SLPS-25369). Pick both disc ISOs together, or the folder of a converted copy. Allow 5 GB per ISO plus 3 GB on the output drive.
4. Choose a new .zpk filename and choose the parts you want. Click Build mod. English voices and subtitles stay enabled. Clear the sound effects checkbox for untouched US audio.
5. Copy the verified pack into mods/x2 in the Project Zohar user folder and enable it in the launcher. Keep only one version active.

For a terminal build use ./Episode-II-Builder --cli --help to see the options.

This builds the same restoration as Windows v1.0.0. No game assets or disc images are included. Keep your generated mod private.
Report problems at https://github.com/CursedTolonos/project-zohar-episode-ii-restoration/issues

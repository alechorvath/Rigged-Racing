# Rigged Racing

![Rigged Racing title on a checkered banner](dev/banner.png)

Rigged Racing is a top-down racing prototype by BigAl25 for [GMTK Game Jam 2023](https://itch.io/jam/gmtk-2023/rate/2162727). The cars drive themselves. Drop oil barrels and bear traps in front of rivals, or give the red car a boost with a gas can.

GMTK Game Jam 2023 submission: #2819 overall and #2361 in Enjoyment. The jam had 6,677 entries; this result is based on 9 ratings. [Results](https://itch.io/jam/gmtk-2023/rate/2162727)

[Windows build on itch.io](https://bigal25.itch.io/rigged-racing)

![Rigged Racing cover showing four pixel-art cars on a track](dev/cover.png)

This source snapshot came from `GMTK 2023.zip`. Its exact revision and match to the Windows build are unverified.

## Run from source

Run these commands with Python 3 from the repository root.

```sh
python3 -m pip install -r requirements.txt
python3 rigged_racing.py
```

## Controls

| Input | Action |
| --- | --- |
| Left mouse button | Select **Start** or **Tutorial**, or drag and release items during a race |
| Right mouse button | Switch the camera between the red car and the leading rival |
| Space | Restart after the race ends |
| Esc | Exit the tutorial |

## Source layout

- `rigged_racing.py` runs the menu, tutorial, race, and item effects.
- `ui.py`, `sprite.py`, `text.py`, and `particles.py` support the interface, sprite animation, text, and visual effects.
- `data/` contains the game art, font, music, and sound effects. `dev/` contains editable Aseprite files, artwork, and visual references.

## Credits

- Game by BigAl25. [itch.io page](https://bigal25.itch.io/rigged-racing)
- Music is “Muscle Car” by 80s Stallone, as credited in [credits.txt](credits.txt).
- Fibberish by Nathan Scott. The bundled font identifies its license as [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [Font page](https://caffinate.itch.io/fibberish)
- Sweetie 16 palette by GrafxKid. [Palette page](https://lospec.com/palette-list/sweetie-16)

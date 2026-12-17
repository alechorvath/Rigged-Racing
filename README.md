# Rigged Racing

![Rigged Racing cover showing four pixel-art cars on a track](dev/cover.png)

Rigged Racing is a top-down racing prototype by BigAl25 for [GMTK Game Jam 2023](https://itch.io/jam/gmtk-2023/rate/2162727). The cars drive themselves. Drop oil barrels and bear traps in front of rivals, or give the red car a boost with a gas can.

This source snapshot came from `GMTK 2023.zip`. Its exact revision and relationship to the [Windows build on itch.io](https://bigal25.itch.io/rigged-racing) are unverified. The cover matches the itch.io cover.

## Run from source

Run these commands with Python 3 from the repository root.

```sh
python3 -m pip install -r requirements.txt
python3 rigged_racing.py
```

Choose **Start** or **Tutorial** with the mouse. Hold the **left mouse button** to grab and drag items, then release to drop them. **Right-click** to switch the camera between the red car and the leading rival. Press **Space** after the race to restart or **Esc** to leave the tutorial.

## Source and art

- `rigged_racing.py` runs the menu, tutorial, race, and item effects. The other Python files handle rendering, UI, and particles.
- `data/` contains the game art, font, music, and sound effects. `dev/` contains editable Aseprite files, artwork, and visual references.

## Credits

- Game by BigAl25. [itch.io page](https://bigal25.itch.io/rigged-racing)
- Music is “Muscle Car” by 80s Stallone, as credited in [credits.txt](credits.txt).
- Fibberish by Nathan Scott. The bundled font identifies its license as [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [Font page](https://caffinate.itch.io/fibberish)
- Sweetie 16 palette by GrafxKid. [Palette page](https://lospec.com/palette-list/sweetie-16)

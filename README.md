# Dakar · Microsoft Flight Simulator 2024

[Download version 1.17.2](https://github.com/Devinci297/Dakar-MSFS2024/releases/download/v1.17.2/Dakar-MSFS2024-1.17.2.zip) · [Release notes](https://github.com/Devinci297/Dakar-MSFS2024/releases/tag/v1.17.2) · [Credits](CREDITS.txt)

![The African Renaissance Monument above the summit terrace](gallery/01-Monument.png)

Fly over Ouakam on the western edge of Dakar. Follow the flags down from the African Renaissance Monument to the outdoor theatre, where spectators watch Senegal play Morocco on the big screen. Look for the murals under the bridge and the curved wall across the avenue. West of the monument, the Phare des Mamelles overlooks the coast.

## Changes in 1.17.2

The plaza now has 38 standing spectators facing the screen. They are part of the 109 animated visitors bundled with the scenery. The stairs, summit and benches also use 33 native passenger placements, so crowd size can vary with the simulator. Screenshots show the earlier crowd.

## Installation

1. Download **Dakar-MSFS2024-1.17.2.zip** from the release assets. GitHub’s automatic source archives do not contain the compiled scenery.
2. Close MSFS and move any older copy of this package outside Community. Extract **devinci-landmark-dakar** to your MSFS 2024 Community folder. Both `manifest.json` and `layout.json` belong directly inside that folder.
3. Restart the simulator. Search for **DKR1**, a fictional helicopter start facing the monument, or fly to **14.722144, -17.494955**.

Requires MSFS 2024 version 1.9.36 or later. The match playback and commentary are included.

| Grand staircase | Mamelles lighthouse |
| --- | --- |
| ![Looking down the flag-lined staircase](gallery/04-Stairs.png) | ![Lighthouse overlooking Dakar](gallery/05-Lighthouse.png) |
| ![Match spectators at the plaza](gallery/06-Match.png) | ![Standing beneath the illuminated monument](gallery/09-Illumination.png) |

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). See [credits and third-party notices](CREDITS.txt). No separate redistribution rights are granted for the broadcast or commentary.


## Working with the SDK project

The [published scenery](https://www.devinci-design.com/products/dakar-african-renaissance-monument-msfs2024) and the [v1.17.2 SDK project](https://github.com/Devinci297/Dakar-MSFS2024/tree/v1.17.2/MSFS/Dakar2024) include separate bridge and street models for Avenue Cheikh Anta Diop. The package includes nine animated visitor models alongside the native passenger placements.

Install Git LFS before cloning. The match uses 95 texture sheets stored in LFS.

```powershell
git lfs install
git clone https://github.com/Devinci297/Dakar-MSFS2024.git
cd Dakar-MSFS2024
git lfs pull
git lfs fsck
```

In the MSFS 2024 DevMode Project Editor, open [Dakar.xml](MSFS/Dakar2024/Dakar.xml) and build the package. The compiled folder will be under `MSFS/Dakar2024/Packages`. Keep only one active copy of the scenery when testing.

The repository contains the SDK inputs, including the exported models, textures, placements and match assets. The original modeling workspace, source video, caches and compiled packages are excluded.

### Offline checks

With Python 3.11 or later, run these commands from the repository root. The checks inspect the exported geometry, LODs, lights, textures and visitor placements without starting the simulator.

```powershell
python -m pip install numpy Pillow
python MSFS/validate.py
python MSFS/check_visitors.py
```

See the [passenger placement guide](MSFS/Dakar-Passengers.md) for the container IDs, altitude conventions and in-simulator checks.

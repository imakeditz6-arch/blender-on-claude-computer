# Monster Forge

3D models, pictures and videos made with Blender from code, on Claude's cloud computer.

![Five monsters](dragons/creatures_poster_4k.png)

## What is inside

| Project | Finished files | Code |
| --- | --- | --- |
| **Cartoon dragon** | `dragon/cartoon_dragon.png`, `.blend` files, fire, spin and "how it was built" videos | `dragon/scripts/` |
| **Dragon fight** | `dragons/dragon_fight.mp4`, `dragons/sheet_black_dragon.png`, `dragons/sheet_white_dragon.png` | `dragons/scripts/` |
| **Block city** | `dragons/block_city_4k.png`, `dragons/block_city_sky_4k.png` | `dragons/city/` |
| **Japan film** | `japan/japan_film.mp4` (20 seconds, 1080p, with voice, music and nature sounds) | `japan/` |
| **Japan film, separate pieces** | `japan/capcut/` (4 silent 1080p clips, 4 voice lines, music, nature sounds, to edit in CapCut or another app) | `japan/capcut.py` |
| **Three-voice scene** (calm girl, shocked boy, his friend) | `voices/girlfriend_scene.mp3` (with music), `voices/girlfriend_voices.mp3` (voices only) | `voices/say.py`, `voices/mix.py` |
| **How the Japan scene is modeled** | `making/making_film.mp4` (18 seconds, 1080p, with music and click sounds) | `making/` |
| **How the whole Japan film is made** | `making/making_full.mp4` (1 minute 15 seconds, 1080p, all four scenes, the editing, then the film) | `making/` |
| **Monster Blender files** | `monsters/`: 5 monsters and 2 big dragons as `.blend`, with skeletons | `dragons/blend/` |
| **Monster collection** | `dragons/monster_studio_offline.html`, `dragons/creatures_poster_4k.png`, 3D files in `dragons/creatures/out/` | `dragons/creatures/` |

## Roblox assets

![Characters](roblox_assets/00_Pictures/Characters.jpg)

All the Roblox style models are in `roblox_assets/`. Every folder has a picture sheet in `roblox_assets/00_Pictures/`.

| Folder | What is inside |
| --- | --- |
| `01_Characters` | 146 characters, with a skeleton |
| `02_Hairs`, `03_Jackets`, `04_Clothes_Pictures` | 49 hairs, 16 jackets, shirt and pants pictures |
| `05_Buildings`, `06_Story_Places` | 67 buildings, 67 places with rooms and streets |
| `07_Towns_And_Kingdoms` | a city, a town, an ancient town and 5 kingdoms |
| `08_Swords_And_Weapons`, `09_Items` | 52 weapons, 30 items |
| `10_Creatures`, `11_Realistic_Monsters` | 33 creatures and 13 realistic monsters, with moves |
| `12_Powers` | effect pictures, sounds, videos on black, a Roblox power pack |
| `13_Animations` | 125 moves for the characters |
| `14_Faces` | eyes and mouths |
| `15_Extras` | 186 Roblox builds, the modelling kit, the Loop Stories skill |

`manifest.json` is the list that the Loop Stories skill reads to find characters, places, moves and faces.

## Monster studio

Download `dragons/monster_studio_offline.html` and open it in a browser. Pick a monster, tap **Animate**, drag the dots, move the red line, pose again and press **Play**. It needs no internet and no Blender.

The five monsters in `dragons/creatures/out/` are standard `.glb` files, each with a skeleton and 6 moves. Their sounds are in `dragons/creatures/page/snd/`.

## Running the code

- The scripts expect this repository at `/home/user/blender-on-claude-computer` and Blender's Python (bpy 5.3) at `/opt/blender53/venv/bin/python`, with numpy, scipy, numba, Pillow, OpenEXR, xatlas and fast_simplification.
- `build/` and `dragons/tex/` are not saved here. The scripts make them again, so the first run is slow. For the skin textures, run `scripts/tex.py scales` from the `dragons/` folder, then the same with `pebble` and `noise`.
- To rebuild a monster: `bakeall.sh`, then `pack.sh gaunt` (or another name) in `dragons/creatures/`.
- To rebuild the offline studio: `npm install`, then `python3 make_offline.py` in `dragons/creatures/webtools/`.

## Japan film

`all.sh` renders the key pictures, `finish.sh` makes the in-between frames with mist, petals and light, `sound.py` makes the music and mixes it with the voice, and `film.py` joins everything. The voice lines in `japan/voice/` were made with the free Kokoro voice model.

## Fonts

Yuji Syuku, Grenze Gotisch, Alegreya Sans and Fredoka use the SIL Open Font License, and Luckiest Guy uses the Apache License 2.0. The licence texts are next to the font files.

## How the Japan scene is modeled (`making/`)

An 18 second time-lapse of the gate scene being modeled again in the normal desktop version of Blender (4.0.2) on a virtual PC screen: extrude, scale, bevel, loop cuts, soft edit, sculpting, modifiers, colours and camera. It is a re-creation played by scripts, not a recording of a person. The scripts send mouse and keyboard events to the real Blender window; the fast tree growth, rock copies and colours are filled in by script, and the last picture is a finished frame of the Japan film.

`gate.py`, `tree.py`, `land.py` and `fin.py` are the four parts of the session, `drive.py` moves the mouse and presses the keys, `all.sh` records everything, `cut.py` makes the timeline, `sound.py` the music and clicks, and `film.sh` joins it.

`making_full.mp4` shows the whole film being made: the gate at the lake, the tunnel of gates, the lantern path, the pagoda, then the clips, voice and music on Blender's video timeline, and the finished 20 second film at the end. `tunnel.py`, `path.py`, `pagoda.py` and `clips.py` are the four new sessions (`kit.py` holds the moves they share, `assets.py` prepares the tree, gate and mountain that are used again), `whole_rec.sh` records them, `whole.py` makes the pictures, `whole_sound.py` the sound and `whole.sh` joins it. It is a re-creation in the same way: many copies, trees, ground and plants are placed by script, and each scene ends with finished frames of the film.

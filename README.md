# blender-on-claude-computer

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
| **Apex Velocity racing game** with the Falke GT car | `racing/apex_velocity.html` (one file, plays offline on a phone or computer), `racing/falke_gt_*.png`, `racing/out/falke_gt.glb` and `.blend` files | `racing/blender/`, `racing/game/` |
| **Monster collection** | `dragons/monster_studio_offline.html`, `dragons/creatures_poster_4k.png`, 3D files in `dragons/creatures/out/` | `dragons/creatures/` |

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

## Apex Velocity (`racing/`)

A 3D racing game with the **Falke GT**, a sports coupe made in Blender from code. The car is inspired by modern German sports coupes (long bonnet, split grille, slim headlights, fastback roof, quad exhausts) but has no real badges or names.

**Play:** download `racing/apex_velocity.html` and open it in Chrome on your phone or computer. It needs no internet and no install (2.5 MB). Turn the phone sideways.

- **Race**: 1, 3 or 5 laps against 5 computer drivers (easy, normal, hard) on the 3.2 km Nordwald Circuit, with start lights, positions, lap times and results.
- **Time trial**: drive alone, your best lap is saved.
- **Garage**: 8 paint colours and 3 wheel colours.
- **Controls on a phone**: ◀ ▶, GAS, BRAKE, DRIFT and NITRO buttons, or tilt steering (Settings). Drifting fills the nitro bar. On a computer: arrow keys, Space to drift, Shift for nitro, C camera, R back on track, P pause.
- **Graphics**: Auto picks Low on phones with 2 GB of memory (3 computer cars, soft blob shadows, simple paint), Medium (real shadows, clear-coat paint, 5 computer cars) or High (sharper shadows, glow on lights, more trees). The picture size also goes down by itself if the game gets slow, so it stays smooth. It uses about 35 MB of memory for its data.
- Sky with moving clouds and sun, tyre smoke, skid marks, dust on the grass, body roll, nitro flames, engine, tyre, wind and crash sounds made in code.
- **PBR materials** (Medium and High): road with bump and shine maps (the polished racing line and the painted lines shine more), grass, curbs and barriers with bump maps, car paint with clear coat and metal flakes, carbon-fibre roof, tyres with tread and sidewall detail, dark glass with real reflections. The car reflects the actual circuit, photographed once when the game starts.
- **Motion blur** (Medium and High, can be turned on or off in Settings): the road and scenery blur with speed while the cars stay sharp, and fast-spinning wheels blur too.
- **No clipping**: cars collide as boxes of their real size (they bounce and spin instead of sinking into each other), car corners stop at the barriers, the chase camera rises over cars behind you and stays inside the barriers, the bonnet camera sits above the bonnet, and the ground stays below the road everywhere.
- **Smooth**: edge smoothing (anti-aliasing) on every setting, soft shadows that do not flicker, a spring-damped camera, smooth trees and a more detailed far-away car.

**Code:** `racing/blender/car.py` builds the car (`RES=1` exports the game model `racing/out/falke_gt.glb`, 36,000 triangles close up and 15,000 far away; `RES=2` saves the detailed `racing/out/falke_gt_render.blend`). `racing/blender/render.py` makes the studio pictures. The game is in `racing/game/src/` (three.js 0.188): run `npm install`, then `npm run build` in `racing/game/` to make `racing/apex_velocity.html` again. Adding `?auto` to the address lets the computer drive your car, `?fast=3` speeds up time and `?fixed=60` moves the game exactly 1/60 s per frame, for testing.

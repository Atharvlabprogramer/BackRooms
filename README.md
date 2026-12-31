# THE EXIT DOESN'T EXIST

A first-person psychological horror game in Python, using Ursina Engine 8 on Panda3D 1.10.

## Run

    python3 main.py

Uses the system Python installation. No virtual environment is needed. Requires `ursina` (pulls in `panda3d`).

## Controls (keyboard and mouse)

| Action | Key |
|---|---|
| Move | W A S D |
| Look | Mouse |
| Sprint | Shift |
| Crouch | Ctrl or C |
| Interact | E |
| Flashlight on/off | F |
| Replace battery | R |
| Inventory | Tab |
| Pause | Esc |
| Menus | Arrow keys or W/S, Enter |

Controller support was removed for this release.

## Goal

Find the three portal parts (circuit board, lens assembly, power cell) in the maze.
Assemble the portal key at the workbench in the metal room. Activate the violet gate in the far concrete room.
Avoid the thing that walks. Its hearing and sight are simulated, so sprinting and open flashlight beams make it notice you.

## Structure

    main.py                 entry point, screen states, input routing
    config.py               palette, constants, settings and save files
    environment/           level generation, materials, lighting, dust and sparks
    player/                 first-person controller, flashlight
    horror/                 monster AI, psychological events, false exit, notes
    gameplay/               session logic, interaction, inventory
    graphics/presets.py     Nightmare and Liminal presets, applied to real renderer settings
    input/input_manager.py  keyboard, mouse and gamepad input
    audio/audio_manager.py  category volumes, footsteps, spatial sound
    ui/                     menus, settings, HUD, performance overlay
    tools/                  asset download, texture baking, audio synthesis
    tests/                  headless smoke and logic tests
    assets/                 textures, audio, font
    saves/                  settings.json and progress.json (created at runtime)

## Status

Working and tested headlessly (software rendering, no audio device):
- Menu, new game, continue, settings (saved), pause, inventory, notes
- Procedural maze with rooms, doors, fixtures, collectibles, workbench, gate
- Flashlight with battery drain and low-battery flicker
- Monster AI (wander, search, chase), jointed gait, and the death screen
- Components, crafting and portal activation, with save and continue

Known limits:
- The monster and flashlight are built from primitives. No rigged character is used.
- Normal, roughness and metallic maps are downloaded but are not used by the renderer yet.
- Audio has been generated and file-checked only. It has not been listened to.
- Frame rates have not been measured on real hardware.

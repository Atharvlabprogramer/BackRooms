# ASSET_LICENSES.md

Every third-party asset in this project and its licence. Original generated assets are listed for completeness.

## Textures - Poly Haven (CC0 1.0 Universal)
Downloaded from https://api.polyhaven.com and verified by MD5 against the API.
Baked (AO and palette tint) by tools/bake_textures.py. Originals are kept in the same folders.

| Set | Role | Page |
|---|---|---|
| dirty_carpet | floor (carpet) | https://polyhaven.com/a/dirty_carpet |
| decrepit_wallpaper | walls | https://polyhaven.com/a/decrepit_wallpaper |
| ceiling_interior | ceiling | https://polyhaven.com/a/ceiling_interior |
| concrete_floor_02 | concrete floors and walls | https://polyhaven.com/a/concrete_floor_02 |
| green_metal_rust | metal floor, doors | https://polyhaven.com/a/green_metal_rust |

## Font - Special Elite (SIL Open Font License 1.1)
Special Elite by Brian J. Bonislawsky. Obtained from the npm package @fontsource/special-elite 6.0.0
(WOFF2 converted to TTF with fontTools). The package's own LICENSE file is Apache 2.0 and covers its
packaging code only. The font is OFL 1.1. Used for all in-game text.
Fallback: Liberation Mono (SIL OFL 1.1) from the Debian fonts-liberation package, used only if Special Elite is missing.

## Audio - original, generated in this project (no third-party licence)
All WAV files in assets/audio are synthesised by tools/gen_audio.py using numpy:
ambience, footsteps, heartbeat, door creak, monster growl and breath, battery click, pickup chime, portal hum, UI tick.

## Models - original, procedural
The monster and flashlight are built from primitives in code (horror/monster.py, player/flashlight.py).
No third-party 3D model is included. CesiumMan (Khronos glTF sample, CC BY 4.0) was tested and not used,
because it rendered deformed in this Panda3D pipeline.

## Not included (planned)
- A rigged CC0 humanoid model with skeletal animation (for example from Quaternius). Not yet sourced.
- Music tracks. None included; only ambience loops.

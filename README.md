# Miracleborn: Kingdom of the Neverending Toll — Chapter 1 slice

A playable single-page prototype of Chapter 1 (Caldoria), built from the 6 Nov 2026 design handoff in `docs/`.

Online version (shared as "anyone with the link"): https://claude.ai/artifact/14hHSpL8doUzpD4zvuQrvW

## Play it locally

Open `index.html` in Chrome or Edge. It needs an internet connection the first time for the fonts (Google Fonts)
and the 3D engine (three.js r128 from cdnjs). `logo.webp` and `logo-title.webp` must stay next to `index.html`.

## Full screen

The game goes full screen when you tap "Tap to begin". The ⛶ button in the header (or the **F** key) switches it on and off,
and the game remembers if you turned it off. On iPhone, Safari can't make a page full screen; add the game to the Home Screen
and it opens full screen from there.

## Play with friends (private lobbies over Tailscale Funnel)

1. Double-click `start-server.cmd`. It starts `server/server.js` (Node, no dependencies, port 8790) and
   shares it publicly with Tailscale Funnel on port 8443.
2. Everyone opens **https://plantstism.tail453247.ts.net:8443/**. Friends do not need Tailscale.
3. One player picks **Host a lobby**. The 5-letter code (and a join link) appears.
   Others pick **Join lobby** and enter the code, or open the link.
4. The host chooses how many AI rivals fill the empty seats (up to 5 players in total) and presses **Start the game**.

How it works: the host's browser runs the game. Each player's choices (dialogs, forks in the road,
battles, level-ups, item use) show on their own screen, and the board stays in sync for everyone.
If a player drops out, the AI plays their seat until they reload the page and rejoin.
If the host closes their tab, the lobby ends. The server only serves the game files, never `docs/` or `backups/`.

To stop sharing: `tailscale funnel --https=8443 off`.

## Art

- The 3D map uses smooth terrain shading with procedural ground detail, terrain-following stone roads,
  masonry town foundations, depth-colored water with animated shoreline foam, and framed town labels.
  High renders at 1.5x resolution; Auto can lower resolution when performance drops.
  `tools/tests/map-quality.cjs` checks desktop/mobile rendering, graphics presets and map connections.

- The six playable heroes use the redesigned 16-bit sheets in `assets/class-1-animations/`.
  Run `python tools/import_class1_redesign.py` to rebuild their embedded standing and animation atlases.
  Each hero has idle, attack, hurt and death sequences; death holds its last pose. Existing monster IDs are preserved.
  Movement and guard use neutral idle poses because these sheets contain no separate walk or guard animations.

- `assets/atlas-*.webp`: sprite atlases cut from the art sheets by `tools/cut_sprites.py` (buildings, stalls and
  nature from `elements/`, the character stickers, the villains in `villian/`, the log sheet and the villains'
  walking frames) and `tools/cut_anims.py` (the
  character animation sheet). The scripts embed the atlases in `index.html`, so rerun them after changing a sheet.
- `assets/hero-sheet.png`: the animated hero, cut by `tools/make_hero_sheet.py` (no longer a selectable character).
- `logo-badge.webp`: the round badge logo, used on the title screen and in the header.
- Recorded sound effects (coins, footsteps, battle hits, menu clicks, chests, level-up and victory jingles): **Kenney**
  (kenney.nl), CC0 1.0: *RPG Audio*, *Interface Sounds* and *Music Jingles*, fetched from OpenGameArt with ASSETMCP.
  `tools/patches/apply_kenney_sfx.py` embeds them in `index.html` (change the choices there and re-run it); the source
  files are in `C:\Users\User\mcp-servers\ASSETMCP\assets`.
- Pixel-art effects (`SFVFX` in `index.html`): Sprite Fusion's open source VFX library (MIT), sources in `tools/vfx/src/`.
  To change them, edit `tools/vfx/runtime.js` (where effects are placed) and run `node tools/vfx/build_vfx.js` then
  `python tools/vfx/embed_vfx.py`. Which effect plays when is set in `battleVfx` and `battleWeather` in `index.html`.

## What's in this folder

| Path | What it is |
|---|---|
| `index.html` | The whole game: rules, map, 3D board, battles, music and sound, all in one file |
| `logo.webp`, `logo-title.webp` | Title-screen logo and the header logo used by the game |
| `assets/logo-original.png` | The original logo artwork |
| `docs/` | The project brief (PDF) and its extracted text |
| `backups/` | Earlier versions of the game file (v2 flat board → v11 before the dark theme) |
| `tools/patches/` | The scripts that applied each round of changes (history of how the file was built) |
| `tools/tests/` | Playwright scripts used to test the game in a browser (paths inside point to the old working folder; update `out` before reusing) |
| `screenshots/` | Pictures from testing |

## Where to change things in `index.html`

- `CONFIRMED` — values the brief locks (Toll 100, 200 Bronze, stats, shop prices, the exact Chapter 1 line).
- `PROVISIONAL` — every number the brief leaves open (die, combat, prices, round limit, town income…). Change these freely.
- `JOBS`, `PLAYABLE_JOBS`, `JOB_PATHS` — Dreamer and the 13 classes from the Season 0 handoff (`Miracleborn_Project_Handoff_Detailed.pdf`), applied by `tools/patches/apply_handoff_1117.py`.
- `ENCOUNTER_TABLE`, `EVENT_TABLE`, `EVENTS`, `TRAPS`, `MONSTER_ROLES` — what happens on Wilds, Event and Trap spaces.
- `HEX`, `TERRAIN`, `SPECIAL_HEXES`, `buildMap`, `placeSpecials` — the hex map (handoff §5): a 9-ring hex grid with twelve
  terrains, 7-hex towns, a 19-hex Crownhold and the Season 0 special hexes. `hexMove` uses the whole roll (stops short only at a villain, Deep Water, the edge or unaffordable Water); Water costs 2,
  Deep Water is blocked, and only the hex you stop on does anything. Games saved on the old road board still load and play on it.
- `LIFE_JOBS`, `LIFE_RECIPES`, `LIFE`, `GOODS`, `FOOD`, `TOOLS`, `WEAR` — life jobs (handoff §4): Guild Licenses, Mastery,
  skill checks, High Grade, market tax and gear repairs.
- `MONSTER_TIERS`, `HANDOFF_SCALE` — the handoff's monster stat ranges and the one conversion to this game's numbers.
- The hex map, life jobs and monster tiers were applied by `tools/patches/apply_handoff_1122.py`. Tests:
  `node tools/tests/hexmap.cjs` (rule checks, desktop and mobile) and `node tools/tests/hexplay.cjs` (plays turns, licenses, crafting).
- PvP criticals for both players, skins in the game (portrait opens the Wardrobe) and the hex look (textured ground, water,
  lava): `tools/patches/apply_pvp_skin_hexlook.py`, tested by `node tools/tests/pvpskin.cjs`.
- `GEAR`, `SPELLS` — equipment and magic (stand-ins; names from the brief's proposed list).
- `REGIONS`, `BESTIARY` — the four regions and their monsters.
- `TOWN_INFO` — placeholder town labels and the proposed mini-boss names.
- `Music` — the soundtrack (map waltz and battle theme), composed in code.
- The look (gold-on-night theme, painted battle arenas, title-screen effects) is one layer at the end of `index.html`,
  kept in `tools/patches/polish10x.html`; the retro 8-bit fonts and pixel boxes are in `tools/patches/retro8bit.css`
  (delete that file and re-run the script to go back to the smooth look). Edit that file, then run `node tools/patches/apply_polish10x.js`.
- The "Build notes" button in the game lists what follows the brief, what is a stand-in, and runs the rule checks.

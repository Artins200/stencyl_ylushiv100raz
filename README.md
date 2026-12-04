# stencyl_ylushiv100raz

A Super Mario-like platformer built in [Stencyl](https://www.stencyl.com/), distributed as a single ready-to-open Stencyl project: `Super_FakeMarioBros.stencyl`.

## Playing

1. Install Stencyl 4.x.
2. Open `Super_FakeMarioBros.stencyl` in Stencyl.
3. Run the game. It boots into the **Menu** scene (id 18): press any key or click/tap **Start Game** to begin at Level 1.

## What's in the game

- **18 playable levels** (scene ids 0–17, “Level 1”–“Level 18”), grouped visually into three biomes: desert/cocoa (tileset 111), ice/snow (tileset 110) and “mc” (tileset 109).
- **Menu** scene (id 18) with a Start Game button, and a **You Win** scene (id 19) shown after Level 18.
- **Lives**: you start with 3 lives (saved game attribute `lives`). Falling out of the level or touching a hazard (Spike UP, Monster) or colliding sideways with an enemy costs one life; at 0 lives you are returned to the menu, otherwise the level reloads.
- **Stompable enemies** (Green Koopa, Pronger, TNT) can be jumped on; contact with Spike UP or Monster is always damaging.
- Each level ends by walking into the exit region at its right edge.
- The HUD draws “Lives” and “Level N / 18” at the top of every level.

## Project notes

- Everything ships inside the one `Super_FakeMarioBros.stencyl` file — no extra assets needed.
- The `.cache` folder was pruned; Stencyl regenerates it on first open.
- Scene tile layers were generated programmatically; collision strips (`terrain`) match the visible tiles row by row.
- Verified structurally (all XML parses, scene `.scn` cell counts match the declared scene size, every event snippet reference resolves) but not yet run inside the Stencyl desktop toolchain — please report anything that misbehaves.
- The original 3-scene upload is preserved in git history (base commit of this branch).

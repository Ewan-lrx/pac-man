# Team Organization, Decisions, and Blockers

## Team Roles (`lhavard` and `ele-roux`)
- **`lhavard`:**
  - **Ghost:** Autonomous corridor movement, chasing behavior, fleeing when edible after super-pacgums, and respawning after being eaten[cite: 14].
  - **Parsing:** Reading the JSON configuration file (including `#` comment lines), enforcing strict validation, applying safe defaults, and logging clear messages without tracebacks[cite: 10, 11].
  - **Cheat Mode:** Cheat features designed to make peer evaluation straightforward (such as invincibility, level skip, ghost freeze, extra lives, or increased speed)[cite: 15].
- **`ele-roux`:**
  - **Game Engine:** Main loop, player movement and collisions, pacgum/super-pacgum/ghost scoring, lives, level timer, pause/resume, and win/loss progression[cite: 13, 14, 15, 16].
  - **Screens:** User interface views, including the main menu (start game, Top 10 highscores, instructions, exit), in-game HUD, pause menu, and end-of-game screens with highscore name entry[cite: 12, 16, 17].

## Decision-Making and Issue Handling
- **Decision-Making:** Module interfaces and shared behaviors were agreed upon together by `lhavard` and `ele-roux` (for instance, what parsed configuration values are exposed to the game and UI, how game states interact with screens and cheat mode, and how `A-Maze-ing` is invoked with `PERFECT = False` and fixed seed `42` on level 1)[cite: 10, 11, 13, 15].
- **Issue Handling:** Bugs and edge cases discovered during gameplay and configuration tests were addressed directly in the owning module and re-checked against the game loop.

## Blockers and Conflicts
- **Competing Workload on *Transcendance* (`ele-roux`):** `ele-roux`'s involvement in *Transcendance* near the end of the project delayed final polish and submission.
  - *Mitigation:* Prioritized stabilizing core functionality early, kept communication open around availability, and completed the final push once time opened up.

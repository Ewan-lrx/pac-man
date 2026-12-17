# Risk Analysis and Mitigation

| Risk | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Malformed configuration file** (missing keys, invalid values such as negative integers or strings instead of integers, comments, unexpected fields)[cite: 10, 11] | High (crashes or inconsistent game state) | Strict parsing paired with safe default values, clear user-facing/log messages, and no raw Python tracebacks[cite: 10, 11]. |
| **External `A-Maze-ing` package dependency** (reinstalled during peer review, must not be modified, or generator errors)[cite: 11] | Medium to High | Consume the assigned package as-is without modifying it, adapt the loader to its interface (`PERFECT = False`), and handle generator failures cleanly[cite: 11]. |
| **End-of-project schedule slip due to *Transcendance*** | Medium on final submission timing | Modular task split from early November and incremental feature integration so core mechanics were already in place before final wrap-up. |
| **Integration issues across modules** (*parsing*, *game engine*, *screens*, *ghost*, *cheat mode*) | Medium | Frequent end-to-end playtesting and verification of game state transitions (lives, score, levels, timers, pause, game over / victory)[cite: 16]. |

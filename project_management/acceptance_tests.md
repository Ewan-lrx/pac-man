# Acceptance Test Plan and Testing Summary

## Configuration Parsing Tests
- **Missing Keys:** Tested configuration files missing expected keys to verify that default values are applied cleanly with informative messages and no tracebacks[cite: 10, 11].
- **Invalid Values:** Tested malformed values—such as negative integers, strings where integers are expected, or out-of-range values—to verify strict checks, fallback to safe defaults, and clean error reporting without crashing[cite: 10, 11].

## Gameplay Testing (*Playtesting*)
Because this project is a game, most features were tested directly by playing through scenarios:
- **Screen Flow & UI:** Navigating from the main menu into a game, pausing and resuming, reaching win or lose states, entering a player name for the Top 10 highscores, and returning to the main menu[cite: 12, 16, 17].
- **Core Gameplay:** Moving through corridors, collecting pacgums and super-pacgums, losing lives and respawning, advancing across levels, tracking score and remaining time, and triggering cheat-mode options during peer-review style runs[cite: 13, 14, 15, 16].

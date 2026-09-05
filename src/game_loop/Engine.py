"""Engine: top-level orchestrator, holds the currently active screen.

Knows nothing about pygame — it only deals in GameState objects and
plain strings for keys. GameLoop is the only piece that translates
pygame events into calls on this class.
"""

from typing import Any, Dict

from .GameState import GameState
from ..graphic.screens.MenuState import MenuState


class Engine:
    """Delegates every key press and frame tick to the active GameState."""

    def __init__(self, config: Dict[str, Any]) -> None:
        """Start on the main menu, built from the parsed config dict."""
        self.state: GameState = MenuState(config)

    def on_key(self, key: str) -> None:
        """Forward a key press to the active state, switching if needed."""
        next_state = self.state.handle_key(key)
        if next_state is not None:
            self.state = next_state

    def on_frame(self, dt: float, surface: Any) -> None:
        """Advance and render the active state for one frame."""
        next_state = self.state.update(dt)
        if next_state is not None:
            self.state = next_state
        self.state.render(surface)

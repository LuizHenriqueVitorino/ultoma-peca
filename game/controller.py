"""Coordinates user actions between the view and the game domain."""

from collections.abc import Callable
from typing import Protocol

from .domain import Game, GameState


class GameView(Protocol):
    def set_callbacks(
        self,
        on_remove: Callable[[tuple[int, ...]], None],
        on_restart: Callable[[], None],
    ) -> None: ...

    def render(self, state: GameState, message: str) -> None: ...


class GameController:
    def __init__(self, game: Game, view: GameView) -> None:
        self._game = game
        self._view = view
        self._view.set_callbacks(self.remove_pieces, self.restart)
        self._render("Selecione de 1 a 3 peças no tabuleiro.")

    def remove_pieces(self, piece_ids: tuple[int, ...]) -> None:
        try:
            result = self._game.remove_pieces(piece_ids)
        except ValueError as error:
            self._render(str(error))
            return

        if result.red_piece_taken:
            message = (
                f"Jogador {result.player} retirou a peça vermelha e perdeu. "
                f"Jogador {result.winner} venceu!"
            )
        else:
            amount = len(result.removed_piece_ids)
            label = "peça" if amount == 1 else "peças"
            message = f"Jogador {result.player} retirou {amount} {label}."
        self._render(message)

    def restart(self) -> None:
        self._game.restart()
        self._render("Nova partida. Selecione de 1 a 3 peças.")

    def _render(self, message: str) -> None:
        self._view.render(self._game.state, message)

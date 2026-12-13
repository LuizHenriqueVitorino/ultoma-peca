"""Domain rules for the Last Piece game."""

from dataclasses import dataclass


BOARD_COLUMNS = 5
BOARD_ROWS = 3
TOTAL_PIECES = BOARD_COLUMNS * BOARD_ROWS
RED_PIECE_ID = (TOTAL_PIECES // 2)  # Center cell in a row-major 5x3 board.
MAX_PIECES_PER_TURN = 3


@dataclass(frozen=True)
class GameState:
    """Immutable snapshot of the current match."""

    remaining_piece_ids: frozenset[int]
    current_player: int
    finished: bool

    @property
    def remaining_count(self) -> int:
        return len(self.remaining_piece_ids)


@dataclass(frozen=True)
class MoveResult:
    player: int
    removed_piece_ids: tuple[int, ...]
    red_piece_taken: bool
    winner: int | None


class Game:
    """Owns the match state and validates every move."""

    def __init__(self) -> None:
        self.restart()

    @property
    def state(self) -> GameState:
        return GameState(
            remaining_piece_ids=frozenset(self._remaining_piece_ids),
            current_player=self._current_player,
            finished=self._finished,
        )

    def restart(self) -> None:
        self._remaining_piece_ids = set(range(TOTAL_PIECES))
        self._current_player = 1
        self._finished = False

    def remove_pieces(self, piece_ids: tuple[int, ...]) -> MoveResult:
        if self._finished:
            raise ValueError("A partida já terminou. Recomece para jogar novamente.")
        if not 1 <= len(piece_ids) <= MAX_PIECES_PER_TURN:
            raise ValueError("Selecione de 1 a 3 peças.")
        if len(set(piece_ids)) != len(piece_ids):
            raise ValueError("Uma peça não pode ser selecionada mais de uma vez.")
        if any(piece_id not in self._remaining_piece_ids for piece_id in piece_ids):
            raise ValueError("Uma das peças selecionadas já foi retirada.")

        player = self._current_player
        red_taken = RED_PIECE_ID in piece_ids
        self._remaining_piece_ids.difference_update(piece_ids)

        if red_taken:
            self._finished = True
            winner = 2 if player == 1 else 1
        else:
            self._current_player = 2 if player == 1 else 1
            winner = None

        return MoveResult(
            player=player,
            removed_piece_ids=piece_ids,
            red_piece_taken=red_taken,
            winner=winner,
        )

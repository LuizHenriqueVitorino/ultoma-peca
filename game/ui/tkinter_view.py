"""Tkinter graphical interface for the game."""

from collections.abc import Callable
import tkinter as tk

from ..domain import (
    BOARD_COLUMNS,
    BOARD_ROWS,
    RED_PIECE_ID,
    GameState,
    MAX_PIECES_PER_TURN,
)


class TkinterGameView:
    BG = "#101827"
    PANEL = "#192438"
    TEXT = "#f3f6fc"
    MUTED = "#9eabc0"
    BLUE = "#3478f6"
    RED = "#ef5350"
    SELECTED = "#4dd4a4"

    def __init__(self, root: tk.Tk) -> None:
        self._root = root
        self._state: GameState | None = None
        self._selected_piece_ids: set[int] = set()
        self._on_remove: Callable[[tuple[int, ...]], None] = lambda _ids: None
        self._on_restart: Callable[[], None] = lambda: None

        root.title("A Última Peça")
        root.geometry("820x700")
        root.minsize(620, 580)
        root.configure(bg=self.BG)
        self._build_ui()

    def set_callbacks(
        self,
        on_remove: Callable[[tuple[int, ...]], None],
        on_restart: Callable[[], None],
    ) -> None:
        self._on_remove = on_remove
        self._on_restart = on_restart

    def _build_ui(self) -> None:
        main = tk.Frame(self._root, bg=self.BG, padx=34, pady=26)
        main.pack(fill="both", expand=True)

        tk.Label(
            main, text="A ÚLTIMA PEÇA", bg=self.BG, fg=self.TEXT,
            font=("Segoe UI", 25, "bold"),
        ).pack(anchor="w")
        tk.Label(
            main, text="Escolha as peças. Quem retirar a vermelha perde.",
            bg=self.BG, fg=self.MUTED, font=("Segoe UI", 11),
        ).pack(anchor="w", pady=(4, 18))

        status = tk.Frame(main, bg=self.PANEL, padx=18, pady=14)
        status.pack(fill="x")
        self._turn_label = tk.Label(
            status, bg=self.PANEL, fg=self.SELECTED,
            font=("Segoe UI", 15, "bold"),
        )
        self._turn_label.pack(side="left")
        self._count_label = tk.Label(
            status, bg=self.PANEL, fg=self.TEXT,
            font=("Segoe UI", 11, "bold"),
        )
        self._count_label.pack(side="right")

        board_panel = tk.Frame(main, bg=self.PANEL, padx=12, pady=12)
        board_panel.pack(fill="both", expand=True, pady=20)
        self._canvas = tk.Canvas(
            board_panel, bg=self.PANEL, highlightthickness=0, bd=0,
        )
        self._canvas.pack(fill="both", expand=True)
        self._canvas.bind("<Configure>", lambda _event: self._draw_board())
        self._canvas.bind("<Button-1>", self._on_board_click)

        self._message_label = tk.Label(
            main, text="", bg=self.BG, fg=self.MUTED,
            font=("Segoe UI", 11), wraplength=720,
        )
        self._message_label.pack(pady=(0, 12))

        controls = tk.Frame(main, bg=self.BG)
        controls.pack(fill="x")
        self._remove_button = tk.Button(
            controls, text="Selecione 1 a 3 peças", command=self._confirm_move,
            bg=self.BLUE, fg="white", activebackground="#2054bd",
            activeforeground="white", disabledforeground="#73809a",
            font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
            padx=16, pady=12, cursor="hand2",
        )
        self._remove_button.pack(side="left", expand=True, fill="x", padx=(0, 8))
        tk.Button(
            controls, text="Recomeçar", command=self._restart_game,
            bg="#25344e", fg=self.TEXT, activebackground="#314665",
            activeforeground=self.TEXT, font=("Segoe UI", 10, "bold"),
            relief="flat", bd=0, padx=16, pady=12, cursor="hand2",
        ).pack(side="left")

    def render(self, state: GameState, message: str) -> None:
        self._state = state
        self._selected_piece_ids.clear()
        self._turn_label.config(
            text=(f"Jogador {state.current_player} perdeu!" if state.finished
                  else f"Vez do Jogador {state.current_player}"),
            fg=self.RED if state.finished else self.SELECTED,
        )
        count = state.remaining_count
        self._count_label.config(text=f"{count} peça{'s' if count != 1 else ''} no tabuleiro")
        self._message_label.config(text=message, fg=self.TEXT if state.finished else self.MUTED)
        self._update_remove_button()
        self._draw_board()

    def _on_board_click(self, event: tk.Event) -> None:
        if self._state is None or self._state.finished:
            return

        width = max(self._canvas.winfo_width(), 1)
        height = max(self._canvas.winfo_height(), 1)
        column = int(event.x / (width / BOARD_COLUMNS))
        row = int(event.y / (height / BOARD_ROWS))
        if not (0 <= column < BOARD_COLUMNS and 0 <= row < BOARD_ROWS):
            return

        piece_id = row * BOARD_COLUMNS + column
        if piece_id not in self._state.remaining_piece_ids:
            return
        if piece_id in self._selected_piece_ids:
            self._selected_piece_ids.remove(piece_id)
        elif len(self._selected_piece_ids) < MAX_PIECES_PER_TURN:
            self._selected_piece_ids.add(piece_id)
        else:
            self._message_label.config(text="Você pode selecionar no máximo 3 peças.")

        self._update_remove_button()
        self._draw_board()

    def _confirm_move(self) -> None:
        if self._selected_piece_ids:
            self._on_remove(tuple(sorted(self._selected_piece_ids)))

    def _restart_game(self) -> None:
        self._on_restart()

    def _update_remove_button(self) -> None:
        count = len(self._selected_piece_ids)
        finished = bool(self._state and self._state.finished)
        enabled = bool(count and self._state and not finished)
        if finished:
            label = "Partida encerrada"
        elif count == 0:
            label = "Selecione 1 a 3 peças"
        else:
            label = f"Retirar selecionadas ({count})"

        self._remove_button.config(
            text=label,
            state="normal" if enabled else "disabled",
            bg=self.BLUE if enabled else "#25344e",
            fg="white" if enabled else "#8a99b2",
            activebackground="#2054bd" if enabled else "#25344e",
            disabledforeground="#8a99b2",
            cursor="hand2" if enabled else "arrow",
        )

    def _draw_board(self) -> None:
        self._canvas.delete("all")
        if self._state is None:
            return

        width = max(self._canvas.winfo_width(), 1)
        height = max(self._canvas.winfo_height(), 1)
        cell_width = width / BOARD_COLUMNS
        cell_height = height / BOARD_ROWS
        diameter = min(cell_width * 0.58, cell_height * 0.58, 88)

        for piece_id in range(BOARD_COLUMNS * BOARD_ROWS):
            column = piece_id % BOARD_COLUMNS
            row = piece_id // BOARD_COLUMNS
            center_x = (column + 0.5) * cell_width
            center_y = (row + 0.5) * cell_height
            x0 = center_x - diameter / 2
            y0 = center_y - diameter / 2
            x1 = center_x + diameter / 2
            y1 = center_y + diameter / 2

            if piece_id not in self._state.remaining_piece_ids:
                self._canvas.create_oval(
                    x0, y0, x1, y1, fill=self.PANEL,
                    outline="#26344b", width=2,
                )
                continue

            color = self.RED if piece_id == RED_PIECE_ID else self.BLUE
            selected = piece_id in self._selected_piece_ids
            outline = self.SELECTED if selected else ""
            self._canvas.create_oval(
                x0, y0 + 4, x1, y1 + 4, fill="#0d1420", outline="",
            )
            self._canvas.create_oval(
                x0, y0, x1, y1, fill=color,
                outline=outline, width=5 if selected else 0,
            )
            shine = "#ff8a80" if piece_id == RED_PIECE_ID else "#81b0ff"
            self._canvas.create_oval(
                x0 + diameter * 0.22, y0 + diameter * 0.18,
                x0 + diameter * 0.42, y0 + diameter * 0.34,
                fill=shine, outline="",
            )

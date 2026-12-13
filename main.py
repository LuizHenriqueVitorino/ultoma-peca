"""Application entry point."""

import tkinter as tk

from game.controller import GameController
from game.domain import Game
from game.ui.tkinter_view import TkinterGameView


def main() -> None:
    root = tk.Tk()
    view = TkinterGameView(root)
    GameController(Game(), view)
    root.mainloop()


if __name__ == "__main__":
    main()

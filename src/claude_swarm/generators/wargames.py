"""WarGames WOPR terminal — 'SHALL WE PLAY A GAME?' with tic-tac-toe."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.generators.base import register
from claude_swarm.generators.game_common import frame_border_bottom, frame_border_top, frame_row

_INTRO_LINES = [
    "",
    "GREETINGS PROFESSOR FALKEN.",
    "",
    "SHALL WE PLAY A GAME?",
    "",
    "LIST OF GAMES:",
    "",
    "  CHESS",
    "  CHECKERS",
    "  BACKGAMMON",
    "  POKER",
    "  FIGHTER COMBAT",
    "  GUERRILLA ENGAGEMENT",
    "  GLOBAL THERMONUCLEAR WAR",
    "  TIC-TAC-TOE",
    "",
]

_THINKING_PHRASES = [
    "THINKING...",
    "ANALYZING STRATEGY...",
    "COMPUTING OPTIMAL MOVE...",
    "PROCESSING...",
    "EVALUATING POSITIONS...",
]


@register
class WarGamesGenerator:
    """Fixed-frame WarGames WOPR — plays tic-tac-toe against itself."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._phase = "intro"
        self._intro_line = 0
        self._board = [" "] * 9
        self._current_player = "X"
        self._game_number = 0
        self._winner: str | None = None
        self._move_delay = 0
        self._message = ""
        self._games_played = 0
        self._x_wins = 0
        self._o_wins = 0
        self._draws = 0

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        self._tick += 1
        self._step()

        lines: list[Text] = []
        lines.append(frame_border_top(width))

        # WOPR header
        lines.append(frame_row("  WOPR  -  WAR OPERATION PLAN RESPONSE", width, "bold green"))
        lines.append(frame_row("", width))

        if self._phase == "intro":
            for i in range(min(self._intro_line + 1, len(_INTRO_LINES))):
                lines.append(frame_row(f"  {_INTRO_LINES[i]}", width, "green"))
        else:
            # Game header
            gn = (
                f"  GAME #{self._games_played + 1}"
                f"   X:{self._x_wins}  O:{self._o_wins}  DRAW:{self._draws}"
            )
            lines.append(frame_row(gn, width, "bold green"))
            lines.append(frame_row("", width))

            # Tic-tac-toe board
            for row in range(3):
                cells = self._board[row * 3:(row + 1) * 3]
                board_str = f"       {cells[0]} | {cells[1]} | {cells[2]}"
                lines.append(frame_row(board_str, width, "bold bright_green"))
                if row < 2:
                    lines.append(frame_row("      ---+---+---", width, "green"))

            lines.append(frame_row("", width))

            # Status message
            if self._winner:
                if self._winner == "draw":
                    msg = "  A STRANGE GAME."
                    lines.append(frame_row(msg, width, "bold yellow"))
                    lines.append(
                        frame_row("  THE ONLY WINNING MOVE IS", width, "bold yellow")
                    )
                    lines.append(
                        frame_row("  NOT TO PLAY.", width, "bold yellow")
                    )
                else:
                    msg = f"  WINNER: {self._winner}"
                    lines.append(frame_row(msg, width, "bold bright_green"))
            elif self._message:
                lines.append(frame_row(f"  {self._message}", width, "dim green"))
            else:
                msg = f"  {self._current_player}'S MOVE"
                lines.append(frame_row(msg, width, "green"))

        # Pad to fill height
        while len(lines) < height - 1:
            lines.append(frame_row("", width))

        lines.append(frame_border_bottom(width))
        return lines[:height]

    def _step(self) -> None:
        if self._phase == "intro":
            if self._tick % 3 == 0 and self._intro_line < len(_INTRO_LINES):
                self._intro_line += 1
            if self._intro_line >= len(_INTRO_LINES) and self._tick % 3 == 0:
                self._phase = "playing"
                self._new_game()
            return

        if self._winner:
            self._move_delay += 1
            if self._move_delay > 12:
                self._new_game()
            return

        if self._move_delay > 0:
            self._move_delay -= 1
            return

        # Make a move
        self._message = random.choice(_THINKING_PHRASES)
        self._move_delay = random.randint(3, 6)

        empty = [i for i, c in enumerate(self._board) if c == " "]
        if not empty:
            self._winner = "draw"
            self._draws += 1
            self._move_delay = 0
            return

        # Simple AI: try to win, then block, then center, then random
        move = self._find_winning_move(self._current_player)
        if move is None:
            opponent = "O" if self._current_player == "X" else "X"
            move = self._find_winning_move(opponent)
        if move is None and self._board[4] == " ":
            move = 4
        if move is None:
            corners = [i for i in [0, 2, 6, 8] if self._board[i] == " "]
            if corners:
                move = random.choice(corners)
        if move is None:
            move = random.choice(empty)

        self._board[move] = self._current_player
        self._message = ""

        w = self._check_winner()
        if w:
            self._winner = w
            if w == "X":
                self._x_wins += 1
            elif w == "O":
                self._o_wins += 1
            self._move_delay = 0
        elif " " not in self._board:
            self._winner = "draw"
            self._draws += 1
            self._move_delay = 0
        else:
            self._current_player = "O" if self._current_player == "X" else "X"

    def _find_winning_move(self, player: str) -> int | None:
        for i in range(9):
            if self._board[i] == " ":
                self._board[i] = player
                if self._check_winner() == player:
                    self._board[i] = " "
                    return i
                self._board[i] = " "
        return None

    def _check_winner(self) -> str | None:
        wins = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6),
        ]
        for a, b, c in wins:
            if self._board[a] == self._board[b] == self._board[c] != " ":
                return self._board[a]
        return None

    def _new_game(self) -> None:
        self._board = [" "] * 9
        self._current_player = random.choice(["X", "O"])
        self._winner = None
        self._move_delay = random.randint(2, 5)
        self._message = ""
        self._games_played += 1

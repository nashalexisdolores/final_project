from abc import ABC, abstractmethod
import tkinter as tk
from tkinter import messagebox

class chess_piece(ABC):

    def __init__(self, color, symbol):
        self._color = color  
        self._symbol = symbol  

    def get_color(self):
        return self._color

    def get_symbol(self):
        return self._symbol

    @abstractmethod
    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        """Abstraction: Every piece must implement its own movement rules."""
        pass

    def _is_path_clear(self, s_row, s_col, e_row, e_col, board):
        """Helper method to check straight/diagonal lines for obstructions."""
        step_row = 0 if s_row == e_row else (1 if e_row > s_row else -1)
        step_col = 0 if s_col == e_col else (1 if e_col > s_col else -1)

        curr_row, curr_col = s_row + step_row, s_col + step_col
        while (curr_row, curr_col) != (e_row, e_col):
            if board[curr_row][curr_col] is not None:
                return False
            curr_row += step_row
            curr_col += step_col
        return True

class pawn(chess_piece):

    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        direction = -1 if self._color == "White" else 1
        dr = e_row - s_row
        dc = e_col - s_col
        target = board[e_row][e_col]

        if dc == 0 and dr == direction and target is None:
            return True
        if dc == 0 and dr == 2 * direction and target is None:
            init_row = 6 if self._color == "White" else 1
            if s_row == init_row and board[s_row + direction][s_col] is None:
                return True
        if abs(dc) == 1 and dr == direction and target is not None:
            return True
        return False


class rook(chess_piece):

    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        dr, dc = e_row - s_row, e_col - s_col
        if dr == 0 or dc == 0:
            return self._is_path_clear(s_row, s_col, e_row, e_col, board)
        return False


class knight(chess_piece):

    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        dr, dc = abs(e_row - s_row), abs(e_col - s_col)
        return (dr, dc) in [(1, 2), (2, 1)]


class bishop(chess_piece):

    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        dr, dc = abs(e_row - s_row), abs(e_col - s_col)
        if dr == dc:
            return self._is_path_clear(s_row, s_col, e_row, e_col, board)
        return False


class queen(chess_piece):

    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        dr, dc = abs(e_row - s_row), abs(e_col - s_col)
        if s_row == e_row or s_col == e_col or dr == dc:
            return self._is_path_clear(s_row, s_col, e_row, e_col, board)
        return False


class king(chess_piece):

    def is_valid_move(self, s_row, s_col, e_row, e_col, board):
        dr, dc = abs(e_row - s_row), abs(e_col - s_col)
        return dr <= 1 and dc <= 1

class chess_game:

    def __init__(self, root):
        self.root = root
        self.root.title("OOP Python Chess")

        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.turn = "White"
        self.selected_square = None
        self.buttons = [[None for _ in range(8)] for _ in range(8)]

        self._setup_pieces()
        self.create_board()

    def _setup_pieces(self):
        """Populates the board state array using piece class instances."""
        order = [rook, knight, bishop, queen, king, bishop, knight, rook]
        symbols_w = ["♜", "♞", "♝", "♛", "♚", "♝", "♞", "♜"]
        symbols_b = ["♖", "♉", "♗", "♕", "♔", "♗", "♉", "♖"]

        for col in range(8):
            self.board[0][col] = order[col]("Black", symbols_b[col])
            self.board[1][col] = pawn("Black", "♙")
            self.board[6][col] = pawn("White", "♮") 
            self.board[7][col] = order[col]("White", symbols_w[col])

    def create_board(self):
        for row in range(8):
            for col in range(8):
                bg_color = "#DDBB88" if (row + col) % 2 == 0 else "#AA7744"
                piece = self.board[row][col]
                text = piece.get_symbol() if piece else ""

                btn = tk.Button(
                    self.root,
                    text=text,
                    font=("Helvetica", 24),
                    width=3,
                    height=1,
                    bg=bg_color,
                    activebackground="#FFE5B4",
                    command=lambda r=row, c=col: self.on_square_click(r, c),
                )
                btn.grid(row=row, column=col)
                self.buttons[row][col] = btn

    def on_square_click(self, row, col):
        piece = self.board[row][col]

        if self.selected_square is None:
            if piece and piece.get_color() == self.turn:
                self.selected_square = (row, col)
                self.buttons[row][col].config(bg="#7FFFD4")
            elif piece:
                messagebox.showinfo(
                    "Invalid Selection", f"It's {self.turn}'s turn!"
                )
        else:
            s_row, s_col = self.selected_square

            if (s_row, s_col) == (row, col):
                self.reset_board_colors()
                self.selected_square = None
                return

            if piece and piece.get_color() == self.turn:
                self.reset_board_colors()
                self.selected_square = (row, col)
                self.buttons[row][col].config(bg="#7FFFD4")
                return

            moving_piece = self.board[s_row][s_col]

            if moving_piece.is_valid_move(s_row, s_col, row, col, self.board):
                self.board[row][col] = moving_piece
                self.board[s_row][s_col] = None

                if isinstance(piece, king):
                    self.update_gui()
                    messagebox.showinfo(
                        "Game Over", f"{self.turn} wins by capturing the King!"
                    )
                    self.root.quit()
                    return

                self.turn = "Black" if self.turn == "White" else "White"
                self.selected_square = None
                self.reset_board_colors()
                self.update_gui()
            else:
                messagebox.showwarning(
                    "Invalid Move", "That move is not allowed."
                )
                self.reset_board_colors()
                self.selected_square = None

    def reset_board_colors(self):
        for row in range(8):
            for col in range(8):
                bg_color = "#DDBB88" if (row + col) % 2 == 0 else "#AA7744"
                self.buttons[row][col].config(bg=bg_color)

    def update_gui(self):
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                text = piece.get_symbol() if piece else ""
                self.buttons[row][col].config(text=text)


if __name__ == "__main__":
    root = tk.Tk()
    game = chess_game(root)
    root.mainloop()
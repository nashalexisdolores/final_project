import tkinter as tk
from final_project_chess import chess_game


def main():
    root = tk.Tk()
    app = chess_game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
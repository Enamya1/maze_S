# main.py

from maze import Maze
from maze_gui import MazeGUI
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    gui = MazeGUI(root)
    root.mainloop()
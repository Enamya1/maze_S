import tkinter as tk
from maze import Maze
from algorithms.bfs import solve_bfs
from algorithms.a_star import solve_a_star
from node_tree_gui import NodeTreeGUI
from solution_path_gui import SolutionPathGUI

class MazeGUI:
    def __init__(self, master, maze_width=21, maze_height=21):
        self.master = master
        master.title("Maze Solver")

        self.maze_width = maze_width
        self.maze_height = maze_height
        self.cell_size = 20

        self.canvas = tk.Canvas(master, width=self.maze_width * self.cell_size, 
                                height=self.maze_height * self.cell_size, bg="white")
        self.canvas.pack()

        # Drawing mode variables
        self.drawing_mode = False
        self.draw_type = '#' # default to drawing walls

        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<Motion>", self.display_node_info)
        self.canvas.bind("<Leave>", self.hide_tooltip)

        # Controls
        control_frame = tk.Frame(master)
        control_frame.pack()

        generate_button = tk.Button(control_frame, text="Generate New Maze", command=self.generate_maze)
        generate_button.pack(side=tk.LEFT)

        solve_button = tk.Button(control_frame, text="Solve Maze", command=self.solve_maze)
        solve_button.pack(side=tk.LEFT)

        # Algorithm selection
        self.algorithm_var = tk.StringVar(master)
        self.algorithm_var.set("A*") # default value
        algorithm_menu = tk.OptionMenu(control_frame, self.algorithm_var, "BFS", "DFS", "A*")
        algorithm_menu.pack(side=tk.LEFT)

        # Drawing mode controls
        self.drawing_mode_var = tk.BooleanVar(master)
        self.drawing_mode_checkbox = tk.Checkbutton(control_frame, text="Drawing Mode", variable=self.drawing_mode_var, command=self.toggle_drawing_mode)
        self.drawing_mode_checkbox.pack(side=tk.LEFT)

        self.draw_wall_button = tk.Button(control_frame, text="Draw Wall", command=lambda: self.set_draw_type('#'))
        self.draw_wall_button.pack(side=tk.LEFT)
        self.draw_path_button = tk.Button(control_frame, text="Draw Path", command=lambda: self.set_draw_type(' '))
        self.draw_path_button.pack(side=tk.LEFT)
        self.draw_player_button = tk.Button(control_frame, text="Draw Player", command=lambda: self.set_draw_type('P'))
        self.draw_player_button.pack(side=tk.LEFT)
        self.draw_target_button = tk.Button(control_frame, text="Draw Target", command=lambda: self.set_draw_type('T'))
        self.draw_target_button.pack(side=tk.LEFT)

        self.distance_label = tk.Label(control_frame, text="Distance: N/A")
        self.distance_label.pack(side=tk.LEFT)

        self.tooltip = None
        self.tooltip_id = None
        self.node_tree_window = None # Initialize node tree window
        self.solution_path_window = None # Initialize solution path window

        # Resolution controls
        tk.Label(control_frame, text="Width:").pack(side=tk.LEFT)
        self.width_entry = tk.Entry(control_frame, width=5)
        self.width_entry.insert(0, str(maze_width))
        self.width_entry.pack(side=tk.LEFT)

        tk.Label(control_frame, text="Height:").pack(side=tk.LEFT)
        self.height_entry = tk.Entry(control_frame, width=5)
        self.height_entry.insert(0, str(maze_height))
        self.height_entry.pack(side=tk.LEFT)

        apply_resolution_button = tk.Button(control_frame, text="Apply Resolution", command=self.apply_resolution)
        apply_resolution_button.pack(side=tk.LEFT)

        self.maze = Maze(self.maze_width, self.maze_height)
        self.generate_maze()

    def toggle_drawing_mode(self):
        self.drawing_mode = self.drawing_mode_var.get()

    def set_draw_type(self, draw_type):
        self.draw_type = draw_type

    def apply_resolution(self):
        try:
            new_width = int(self.width_entry.get())
            new_height = int(self.height_entry.get())
            if new_width % 2 == 0: new_width += 1 # Ensure odd dimensions
            if new_height % 2 == 0: new_height += 1 # Ensure odd dimensions
            if new_width < 5 or new_height < 5:
                raise ValueError("Maze dimensions must be at least 5x5")

            self.maze_width = new_width
            self.maze_height = new_height
            self.canvas.config(width=self.maze_width * self.cell_size, height=self.maze_height * self.cell_size)
            self.generate_maze() # Regenerate maze with new resolution
        except ValueError as e:
            tk.messagebox.showerror("Invalid Resolution", str(e))

    def generate_maze(self):
        self.maze = Maze(self.maze_width, self.maze_height) # Create a new maze instance
        if self.drawing_mode:
            self.maze.grid = [[' ' for _ in range(self.maze_width)] for _ in range(self.maze_height)]
        else:
            self.maze.generate_recursive_backtracker(1, 1)  # Start generation from (1,1)
        self.maze.set_player(1, 1)
        self.maze.set_target(self.maze_width - 2, self.maze_height - 2)
        self.draw_maze()
        # Clear previous path when generating a new maze
        self.clear_path()

    def on_mouse_down(self, event):
        if self.drawing_mode:
            self.toggle_cell(event.x, event.y)

    def on_mouse_drag(self, event):
        if self.drawing_mode:
            self.toggle_cell(event.x, event.y)

    def toggle_cell(self, pixel_x, pixel_y):
        x = pixel_x // self.cell_size
        y = pixel_y // self.cell_size

        if 0 <= x < self.maze.width and 0 <= y < self.maze.height:
            if self.draw_type == '#':
                self.maze.set_wall(x, y)
            elif self.draw_type == ' ':
                self.maze.grid[y][x] = ' '
            elif self.draw_type == 'P':
                self.maze.set_player(x, y)
            elif self.draw_type == 'T':
                self.maze.set_target(x, y)
            self.draw_maze()

    def solve_maze(self):
        self.clear_path()
        algorithm = self.algorithm_var.get()
        path = None
        distance = "N/A"
        explored_nodes = None
        if algorithm == "BFS":
            path = solve_bfs(self.maze)
        elif algorithm == "A*":
            path, distance, explored_nodes = solve_a_star(self.maze)
            self.last_explored_nodes = explored_nodes
            if self.node_tree_window:
                self.node_tree_window.window.destroy()
            self.node_tree_window = NodeTreeGUI(self.master, explored_nodes, self.maze.player_position, self.maze.target_position, path)

            if self.solution_path_window:
                self.solution_path_window.window.destroy()
            self.solution_path_window = SolutionPathGUI(self.master, path, (self.maze.height, self.maze.width))

        self.draw_explored_nodes(explored_nodes)
        self.draw_path(path)
        self.distance_label.config(text=f"Distance: {distance}")

    def clear_path(self):
        self.canvas.delete("path") # Delete items with tag "path"
        self.canvas.delete("explored") # Delete items with tag "explored"
        self.canvas.delete("explored_links") # Delete items with tag "explored_links"

    def draw_maze(self):
        self.canvas.delete("all")
        for y in range(self.maze.height):
            for x in range(self.maze.width):
                x1, y1 = x * self.cell_size, y * self.cell_size
                x2, y2 = (x + 1) * self.cell_size, (y + 1) * self.cell_size
                if self.maze.grid[y][x] == '#':
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="black", outline="")
                elif (x, y) == self.maze.player_position:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="green", outline="")
                elif (x, y) == self.maze.target_position:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="red", outline="")

        # Draw grid lines
        for x in range(self.maze.width + 1):
            self.canvas.create_line(x * self.cell_size, 0, x * self.cell_size, self.maze.height * self.cell_size, fill="#CCCCCC", tags="grid")
        for y in range(self.maze.height + 1):
            self.canvas.create_line(0, y * self.cell_size, self.maze.width * self.cell_size, y * self.cell_size, fill="#CCCCCC", tags="grid")

    def draw_path(self, path):
        if path:
            for x, y in path:
                x1, y1 = x * self.cell_size, y * self.cell_size
                x2, y2 = (x + 1) * self.cell_size, (y + 1) * self.cell_size
                if (x, y) != self.maze.player_position and (x, y) != self.maze.target_position:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="blue", outline="")

    def draw_explored_nodes(self, nodes):
        if nodes:
            for node_info in nodes:
                x, y = node_info['position']
                x1, y1 = x * self.cell_size, y * self.cell_size
                x2, y2 = (x + 1) * self.cell_size, (y + 1) * self.cell_size
                if (x, y) != self.maze.player_position and (x, y) != self.maze.target_position:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="lightblue", outline="", tags="explored")
            self.draw_node_links(nodes)

    def draw_node_links(self, nodes):
        if nodes:
            for node_info in nodes:
                current_pos = node_info['position']
                parent_pos = node_info.get('parent')
                if parent_pos:
                    x1, y1 = current_pos[0] * self.cell_size + self.cell_size // 2, current_pos[1] * self.cell_size + self.cell_size // 2
                    x2, y2 = parent_pos[0] * self.cell_size + self.cell_size // 2, parent_pos[1] * self.cell_size + self.cell_size // 2
                    self.canvas.create_line(x1, y1, x2, y2, fill="gray", tags="explored_links")

    def display_node_info(self, event):
        if self.drawing_mode_var.get(): # Only display info if not in drawing mode
            return
        x, y = event.x // self.cell_size, event.y // self.cell_size
        if 0 <= x < self.maze.width and 0 <= y < self.maze.height:
            # Find the node in explored_nodes (if A* was run)
            if self.algorithm_var.get() == "A*" and hasattr(self, 'last_explored_nodes') and self.last_explored_nodes:
                for node in self.last_explored_nodes:
                    if node['position'] == (x, y):
                        info = f"Pos: ({x},{y})\nG: {node['g_cost']}\nH: {node['h_cost']}\nF: {node['f_cost']}"
                        self.show_tooltip(event.x, event.y, info)
                        return
            # If not A* or no info, just show coordinates
            info = f"Pos: ({x},{y})"
            self.show_tooltip(event.x, event.y, info)

    def show_tooltip(self, x, y, text):
        if self.tooltip_id:
            self.canvas.after_cancel(self.tooltip_id)
        if self.tooltip:
            self.tooltip.destroy()

        self.tooltip = tk.Toplevel(self.master)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f" +{x + self.canvas.winfo_rootx() + 10}+{y + self.canvas.winfo_rooty() + 10}".strip())

        label = tk.Label(self.tooltip, text=text, background="lightyellow", relief="solid", borderwidth=1,
                         font=("Arial", 10))
        label.pack()

    def hide_tooltip(self, event=None):
        if hasattr(self, 'tooltip'):
            self.tooltip.destroy()
if __name__ == "__main__":
    root = tk.Tk()
    gui = MazeGUI(root)
    root.mainloop()
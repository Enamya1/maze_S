import tkinter as tk

class SolutionPathGUI(tk.Toplevel):
    def __init__(self, master, solution_path, maze_size):
        super().__init__(master)
        self.title("Solution Path")
        self.solution_path = solution_path
        self.maze_size = maze_size
        self.cell_size = 40
        self.padding = 20

        self.canvas_width = self.maze_size[1] * self.cell_size + 2 * self.padding
        self.canvas_height = self.maze_size[0] * self.cell_size + 2 * self.padding

        self.canvas = tk.Canvas(self, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.last_x = 0
        self.last_y = 0

        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)

        self.draw_solution_path()

    def on_mouse_wheel(self, event):
        if event.delta > 0:
            self.scale *= 1.1
        else:
            self.scale /= 1.1
        self.redraw_path()

    def on_button_press(self, event):
        self.last_x = event.x
        self.last_y = event.y

    def on_mouse_drag(self, event):
        self.offset_x += (event.x - self.last_x)
        self.offset_y += (event.y - self.last_y)
        self.last_x = event.x
        self.last_y = event.y
        self.redraw_path()

    def redraw_path(self):
        self.canvas.delete("all")
        self.draw_solution_path()

    def draw_solution_path(self):
        self.canvas.delete("all")
        if not self.solution_path:
            return

        for i, (r, c) in enumerate(self.solution_path):
            x1 = (c * self.cell_size + self.padding) * self.scale + self.offset_x
            y1 = (r * self.cell_size + self.padding) * self.scale + self.offset_y
            x2 = ((c + 1) * self.cell_size + self.padding) * self.scale + self.offset_x
            y2 = ((r + 1) * self.cell_size + self.padding) * self.scale + self.offset_y

            color = "lightblue"
            if i == 0:
                color = "green"  # Start node
            elif i == len(self.solution_path) - 1:
                color = "red"  # Target node

            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=f"({r},{c})", fill="black", font=("Arial", int(10 * self.scale)))

            if i < len(self.solution_path) - 1:
                next_r, next_c = self.solution_path[i+1]
                center_x1 = (c * self.cell_size + self.padding + self.cell_size / 2) * self.scale + self.offset_x
                center_y1 = (r * self.cell_size + self.padding + self.cell_size / 2) * self.scale + self.offset_y
                center_x2 = (next_c * self.cell_size + self.padding + self.cell_size / 2) * self.scale + self.offset_x
                center_y2 = (next_r * self.cell_size + self.padding + self.cell_size / 2) * self.scale + self.offset_y
                self.canvas.create_line(center_x1, center_y1, center_x2, center_y2, arrow=tk.LAST, fill="blue", width=int(2 * self.scale))
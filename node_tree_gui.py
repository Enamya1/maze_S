import tkinter as tk
from PIL import Image, ImageTk
import os
from tkinter import messagebox

class NodeTreeGUI:
    def __init__(self, master, explored_nodes, start_position, target_position, solution_path=None):
        self.master = master
        self.explored_nodes = explored_nodes
        self.start_position = start_position
        self.target_position = target_position
        self.solution_path = solution_path
        self.window = tk.Toplevel(master)
        self.window.title("Node Tree")
        self.window.geometry("1200x900")

        self.canvas = tk.Canvas(self.window, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0

        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)

        # Add a button to save the tree as PNG
        save_button = tk.Button(self.window, text="Save as PNG", command=self.save_as_png)
        save_button.pack(pady=5)

        self.draw_node_tree()

    def save_as_png(self):
        try:
            # Update the canvas to ensure all elements are drawn
            self.window.update_idletasks()

            # Get the bounding box of the content on the canvas
            bbox = self.canvas.bbox("all")
            if bbox is None:  # If canvas is empty
                messagebox.showinfo("Save PNG", "No content to save.")
                return

            x1, y1, x2, y2 = bbox

            # Create a Postscript file from the canvas
            ps_file = "temp_node_tree.ps"
            self.canvas.postscript(file=ps_file, colormode='color', x=x1, y=y1, width=x2-x1, height=y2-y1)

            # Use Pillow to convert Postscript to PNG
            img = Image.open(ps_file)
            output_path = os.path.join("d:\\ty_now\\mase_finder\\img", "node_tree.png")
            img.save(output_path, "png")

            # Clean up the temporary Postscript file
            os.remove(ps_file)

            messagebox.showinfo("Save PNG", f"Node tree saved as {output_path}")
        except Exception as e:
            messagebox.showerror("Save PNG Error", f"Failed to save PNG: {e}")

    def redraw_tree(self):
        self.canvas.delete("all")
        self.draw_node_tree()

    def on_mouse_wheel(self, event):
        if event.delta > 0:
            self.scale *= 1.1
        else:
            self.scale /= 1.1
        self.redraw_tree()

    def on_button_press(self, event):
        self.last_x = event.x
        self.last_y = event.y

    def on_mouse_drag(self, event):
        self.offset_x += (event.x - self.last_x)
        self.offset_y += (event.y - self.last_y)
        self.last_x = event.x
        self.last_y = event.y
        self.redraw_tree()

    def draw_node_tree(self):
        if not self.explored_nodes:
            return

        # Layout parameters
        vertical_spacing = 60 * self.scale  # Increased vertical spacing to accommodate g, h, f costs
        horizontal_spacing = 60 * self.scale # Increased horizontal spacing
        node_radius = 10 * self.scale

        # Calculate subtree heights
        subtree_heights = {}
        children = {}
        for node in self.explored_nodes:
            children.setdefault(node.get('parent'), []).append(node['position'])

        def calculate_height(node_pos):
            if node_pos in subtree_heights:
                return subtree_heights[node_pos]

            height = 1 # For the node itself
            if node_pos in children:
                height += sum(calculate_height(child_pos) for child_pos in children[node_pos])
            subtree_heights[node_pos] = height
            return height

        root_node_pos = self.explored_nodes[0]['position']
        calculate_height(root_node_pos)

        # Assign coordinates
        node_coords = {}
        y_offsets = {None: 0} # Y offset for children of a given parent

        def assign_coords(node_pos, x_level, parent_pos=None):
            current_y = y_offsets[parent_pos]
            node_coords[node_pos] = (x_level * horizontal_spacing + self.offset_x, current_y * vertical_spacing + self.offset_y)
            y_offsets[parent_pos] += subtree_heights[node_pos]

            if node_pos in children:
                y_offsets[node_pos] = current_y # Initialize y_offset for children of current node
                for child_pos in children[node_pos]:
                    assign_coords(child_pos, x_level + 1, node_pos)

        assign_coords(root_node_pos, 0)

        # Draw nodes and links
        for node in self.explored_nodes:
            pos = node['position']
            parent_pos = node.get('parent')
            x, y = node_coords[pos]

            fill_color = "lightblue"
            if pos == self.start_position:
                fill_color = "green"
            elif pos == self.target_position:
                fill_color = "red"
            elif self.solution_path and len(self.solution_path) > 1 and pos == self.solution_path[-2]:
                fill_color = "orange" # Highlight the node before the target in the solution path

            self.canvas.create_oval(x - node_radius, y - node_radius, x + node_radius, y + node_radius, fill=fill_color, outline="black")
            
            # Display g, h, f costs
            g_cost = node.get('g_cost', 'N/A')
            h_cost = node.get('h_cost', 'N/A')
            f_cost = node.get('f_cost', 'N/A')
            
            text_content = f"({pos[0]},{pos[1]})\nG: {g_cost}\nH: {h_cost}\nF: {f_cost}"
            self.canvas.create_text(x, y, text=text_content, font=("Arial", int(8 * self.scale)))

            if parent_pos:
                px, py = node_coords[parent_pos]
                self.canvas.create_line(px + node_radius, py, x - node_radius, y, arrow=tk.LAST)
import random
from algorithms.bfs import solve_bfs
from algorithms.a_star import solve_a_star

class Maze:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[' ' for _ in range(width)] for _ in range(height)]
        self.player_position = None
        self.target_position = None

    def set_wall(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y][x] = '#'

    def set_player(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.player_position = (x, y)

    def set_target(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.target_position = (x, y)

    def generate_recursive_backtracker(self, start_x, start_y):
        # Initialize grid with walls
        self.grid = [['#' for _ in range(self.width)] for _ in range(self.height)]
        
        stack = [(start_x, start_y)]
        visited = set()
        visited.add((start_x, start_y))
        self.grid[start_y][start_x] = ' '

        while stack:
            current_x, current_y = stack[-1]
            
            neighbors = []
            # Define potential directions (dx, dy)
            directions = [(0, 2), (0, -2), (2, 0), (-2, 0)] 
            random.shuffle(directions)

            for dx, dy in directions:
                nx, ny = current_x + dx, current_y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and (nx, ny) not in visited:
                    neighbors.append(((nx, ny), (current_x + dx // 2, current_y + dy // 2)))

            if neighbors:
                (next_x, next_y), (wall_x, wall_y) = random.choice(neighbors)
                self.grid[wall_y][wall_x] = ' '
                self.grid[next_y][next_x] = ' '
                visited.add((next_x, next_y))
                stack.append((next_x, next_y))
            else:
                stack.pop()
        print("Generated Maze:")
        for row in self.grid:
            print("".join(row))
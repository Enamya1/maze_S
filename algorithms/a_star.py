import heapq

def solve_a_star(maze_instance):
    if not maze_instance.player_position or not maze_instance.target_position:
        return None, None, None

    # Heuristic function (Manhattan distance)
    def heuristic(pos1, pos2):
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    # Priority queue: (f_cost, g_cost, position)
    open_set = []
    heapq.heappush(open_set, (0, 0, maze_instance.player_position))

    came_from = {}
    g_cost = {maze_instance.player_position: 0}
    
    explored_nodes = []

    while open_set:
        f_cost, current_g_cost, current_pos = heapq.heappop(open_set)

        if current_pos == maze_instance.target_position:
            path = []
            current = maze_instance.target_position
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(maze_instance.player_position)
            path.reverse()
            return path, g_cost[maze_instance.target_position], explored_nodes

        # Calculate h_cost and f_cost for the current_pos
        h_cost_for_current = heuristic(current_pos, maze_instance.target_position)
        f_cost_for_current = current_g_cost + h_cost_for_current

        explored_nodes.append({
            'position': current_pos,
            'g_cost': current_g_cost,
            'h_cost': h_cost_for_current,
            'f_cost': f_cost_for_current,
            'parent': came_from[current_pos] if current_pos in came_from else None
        })

        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            neighbor = (current_pos[0] + dx, current_pos[1] + dy)

            if 0 <= neighbor[0] < maze_instance.width and \
               0 <= neighbor[1] < maze_instance.height and \
               maze_instance.grid[neighbor[1]][neighbor[0]] != '#':

                tentative_g_cost = g_cost[current_pos] + 1

                if neighbor not in g_cost or tentative_g_cost < g_cost[neighbor]:
                    came_from[neighbor] = current_pos
                    g_cost[neighbor] = tentative_g_cost
                    heapq.heappush(open_set, (tentative_g_cost + heuristic(neighbor, maze_instance.target_position), tentative_g_cost, neighbor))
    return None, None, None
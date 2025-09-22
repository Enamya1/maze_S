import collections

def solve_bfs(maze_instance):
    if not maze_instance.player_position or not maze_instance.target_position:
        return None

    queue = collections.deque([(maze_instance.player_position, [maze_instance.player_position])])
    visited = set([maze_instance.player_position])

    while queue:
        (x, y), path = queue.popleft()

        if (x, y) == maze_instance.target_position:
            return path

        movements = [(0, 1), (0, -1), (1, 0), (-1, 0)]

        for dx, dy in movements:
            nx, ny = x + dx, y + dy

            if 0 <= nx < maze_instance.width and 0 <= ny < maze_instance.height and \
               maze_instance.grid[ny][nx] != '#' and (nx, ny) not in visited:
                visited.add((nx, ny))
                queue.append(((nx, ny), path + [(nx, ny)]))
    return None
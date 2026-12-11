import sys
sys.path.append('..')
import my_parser as p
import utils as u

G = p.input_as_grid('inputs/inp.txt')
G = u.Grid(G)

NORTH = 0
EAST = 1
SOUTH = 2
WEST = 3

NEUTRAL = 0
CONNECTED = 1
DISCONNECTED = 2

ALL_OPTIONS = set("|LJ-F7")
CONNECTED_MAP = [
    (ALL_OPTIONS, set('|LJ'), ALL_OPTIONS - set('|LJ')),
    (ALL_OPTIONS, set('-LF'), ALL_OPTIONS - set('-LF')),
    (ALL_OPTIONS, set('|F7'), ALL_OPTIONS - set('|F7')),
    (ALL_OPTIONS, set('-J7'), ALL_OPTIONS - set('-J7')),
]

map_score = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

def calc_score(G):
    score = 0
    for pos, char in G.items():
        if char not in map_score:
            continue
        score += map_score[char] * (pos.r + 1 + pos.c * 1000)
    return score


def get_possibilities(key):
    options = ALL_OPTIONS.copy()
    for direction, state in enumerate(key):
        options &= CONNECTED_MAP[direction][state]
    return options


def examine_neighbors(grid, pos):
    required = set()
    possible = set()
    states = []

    for direction, neighbor_pos in enumerate(pos.nbs()):
        if neighbor_pos not in grid or grid[neighbor_pos] == '#':
            states.append(DISCONNECTED)
            continue

        neighbor = grid[neighbor_pos]
        if neighbor == '.':
            possible.add(direction)
            states.append(NEUTRAL)
        elif neighbor in CONNECTED_MAP[(direction + 2) % 4][CONNECTED]:
            required.add(direction)
            states.append(CONNECTED)
        else:
            states.append(DISCONNECTED)

    return required, possible, get_possibilities(states)


def trace_loop(grid, start, tile_count):
    start_char = grid[start]
    if start_char not in ALL_OPTIONS:
        return "invalid"

    direction = next(
        side
        for side in range(4)
        if start_char in CONNECTED_MAP[side][CONNECTED]
    )
    current = start
    visited = {start}
    loop_length = 1

    while True:
        next_pos = current.nbs()[direction]
        if next_pos not in grid:
            return "invalid"

        next_char = grid[next_pos]
        if next_char == '#':
            return "invalid"
        if next_pos == start:
            if start_char not in CONNECTED_MAP[(direction + 2) % 4][CONNECTED]:
                return "invalid"
            return "complete" if loop_length == tile_count else "premature"
        if next_char == '.':
            return "open"
        if (
            next_char not in ALL_OPTIONS
            or next_char not in CONNECTED_MAP[(direction + 2) % 4][CONNECTED]
        ):
            return "invalid"
        if next_pos in visited:
            return "invalid"

        visited.add(next_pos)
        loop_length += 1
        entry = (direction + 2) % 4
        exits = [
            side
            for side in range(4)
            if side != entry and next_char in CONNECTED_MAP[side][CONNECTED]
        ]
        if len(exits) != 1:
            return "invalid"
        current = next_pos
        direction = exits[0]


def fix_traces(grid, tile_count):
    while True:
        changed = False
        damaged = []

        for pos, char in grid.items():
            if char != '.':
                continue

            required, _, options = examine_neighbors(grid, pos)
            if not options:
                return None, []
            if len(options) > 1:
                damaged.append((pos, options))
                continue

            grid[pos] = next(iter(options))
            changed = True
            if len(required) == 2:
                status = trace_loop(grid, pos, tile_count)
                if status in ("premature", "invalid"):
                    return None, []
                if status == "complete":
                    return grid, []

        if not changed:
            return grid, damaged


def solve_loop(grid, tile_count):
    grid, damaged = fix_traces(grid, tile_count)
    if grid is None:
        return None

    if not damaged:
        start = next(
            (pos for pos, char in grid.items() if char in ALL_OPTIONS),
            None,
        )
        if start is None or trace_loop(grid, start, tile_count) != "complete":
            return None
        return grid

    pos, options = min(damaged, key=lambda tile: len(tile[1]))
    for char in sorted(options):
        child = grid.copy()
        child[pos] = char
        solution = solve_loop(child, tile_count)
        if solution is not None:
            return solution
    return None


tile_count = sum(char != '#' for char in G.values())
G = solve_loop(G.copy(), tile_count)
if G is None:
    raise RuntimeError("No single loop satisfies the grid constraints")
print(calc_score(G))


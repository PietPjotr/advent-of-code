import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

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
PIPE_CONNECTIONS = {
    char: {
        direction
        for direction in range(4)
        if char in CONNECTED_MAP[direction][CONNECTED]
    }
    for char in ALL_OPTIONS
}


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


# key is a list. 0 means nothing 1 means connected 2 means disconnected
# maps a string to the possibilities
def get_possibilities(key):
    options = ALL_OPTIONS.copy()
    for i, el in enumerate(key):
        options &= CONNECTED_MAP[i][el]
    return options


# return all options for a position 
def find_options(grid, pos):
    connectedness = []
    for direction, neigh_pos in enumerate(pos.nbs()):  # NESW
        if neigh_pos not in grid:
            connectedness.append(DISCONNECTED)
            continue
        neigh = grid[neigh_pos]
        if neigh == '.':
            connectedness.append(NEUTRAL)
        elif neigh == '#':
            connectedness.append(DISCONNECTED)
        else:
            assert neigh in ALL_OPTIONS
            opposite_direction = (direction + 2) % 4
            if neigh in CONNECTED_MAP[opposite_direction][CONNECTED]:
                connectedness.append(CONNECTED)
            else:
                connectedness.append(DISCONNECTED)

    return get_possibilities(connectedness)


def get_constraints(grid):
    cons = {pos: find_options(grid, pos) for pos, char in grid.items() if char == '.'}
    return cons


def update_constraints(grid, constraints, positions, constraint_trail):
    affected = []
    for p in positions:
        assert grid[p] != '.'
        constraint_trail.append((p, constraints[p]))
        del constraints[p]
        for neigh in p.nbs():
            if neigh in constraints:
                constraint_trail.append((neigh, constraints[neigh]))
                constraints[neigh] = find_options(grid, neigh)
                affected.append(neigh)
    return affected


def assign_option(grid, constraints, pos, char, grid_trail, constraint_trail):
    grid_trail.append((pos, grid[pos]))
    grid[pos] = char
    return update_constraints(grid, constraints, [pos], constraint_trail)


def propagate_constraints(grid, constraints, pending, grid_trail, constraint_trail):
    while pending:
        pos = pending.pop()
        options = constraints.get(pos)
        if options is None or len(options) != 1:
            continue

        char = next(iter(options))
        affected = assign_option(
            grid, constraints, pos, char, grid_trail, constraint_trail
        )
        for neigh in affected:
            options = constraints[neigh]
            if not options:
                return False
            if len(options) == 1:
                pending.append(neigh)
    return True


def loop_is_possible(grid):
    pipe_positions = {
        pos for pos, char in grid.items() if char in PIPE_CONNECTIONS
    }
    has_dots = any(char == '.' for char in grid.values())
    if not pipe_positions:
        return has_dots

    links = {pos: set() for pos in pipe_positions}
    open_to_dots = set()
    for pos in pipe_positions:
        neighbors = pos.nbs()
        for direction in PIPE_CONNECTIONS[grid[pos]]:
            neigh = neighbors[direction]
            if neigh not in grid:
                return False
            neigh_char = grid[neigh]
            if neigh_char == '.':
                open_to_dots.add(pos)
                continue
            if neigh_char not in PIPE_CONNECTIONS:
                return False
            opposite = (direction + 2) % 4
            if opposite not in PIPE_CONNECTIONS[neigh_char]:
                return False
            links[pos].add(neigh)

    unseen = set(pipe_positions)
    component_count = 0
    while unseen:
        component_count += 1
        start = unseen.pop()
        component = {start}
        pending = [start]
        while pending:
            pos = pending.pop()
            for neigh in links[pos]:
                if neigh in unseen:
                    unseen.remove(neigh)
                    component.add(neigh)
                    pending.append(neigh)
        if has_dots and not component.intersection(open_to_dots):
            return False

    return has_dots or component_count == 1


def undo_to(grid, constraints, grid_trail, constraint_trail, grid_mark, constraint_mark):
    while len(constraint_trail) > constraint_mark:
        pos, options = constraint_trail.pop()
        constraints[pos] = options
    while len(grid_trail) > grid_mark:
        pos, char = grid_trail.pop()
        grid[pos] = char


def solve_loop(grid):
    working = grid.copy()
    constraints = get_constraints(working)
    if any(not options for options in constraints.values()):
        return None

    grid_trail = []
    constraint_trail = []
    pending = [pos for pos, options in constraints.items() if len(options) == 1]
    decisions = []
    consistent = True

    while True:
        if consistent:
            consistent = propagate_constraints(
                working, constraints, pending, grid_trail, constraint_trail
            )
        pending = []

        if consistent:
            consistent = loop_is_possible(working)
        if consistent and not constraints:
            return working

        if consistent:
            pos, options = min(
                constraints.items(), key=lambda item: len(item[1])
            )
            options = sorted(options)
            decisions.append([pos, options, 1, len(grid_trail), len(constraint_trail)])
            affected = assign_option(
                working, constraints, pos, options[0], grid_trail, constraint_trail
            )
            for neigh in affected:
                if not constraints[neigh]:
                    consistent = False
                    break
                if len(constraints[neigh]) == 1:
                    pending.append(neigh)
            continue

        while decisions:
            pos, options, next_option, grid_mark, constraint_mark = decisions[-1]
            undo_to(
                working, constraints, grid_trail, constraint_trail,
                grid_mark, constraint_mark
            )
            if next_option < len(options):
                decisions[-1][2] += 1
                affected = assign_option(
                    working, constraints, pos, options[next_option],
                    grid_trail, constraint_trail
                )
                consistent = True
                for neigh in affected:
                    if not constraints[neigh]:
                        consistent = False
                        break
                    if len(constraints[neigh]) == 1:
                        pending.append(neigh)
                break
            decisions.pop()
        else:
            return None


solution = solve_loop(G)
if solution is None:
    raise RuntimeError("No single loop satisfies the grid constraints")
G = solution
print(calc_score(G))


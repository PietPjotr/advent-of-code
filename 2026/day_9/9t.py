from collections import deque
from pathlib import Path
import sys
from time import perf_counter


DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
PIPE_MASKS = {
    "|": (1 << 0) | (1 << 2),
    "-": (1 << 1) | (1 << 3),
    "L": (1 << 0) | (1 << 1),
    "J": (1 << 0) | (1 << 3),
    "7": (1 << 2) | (1 << 3),
    "F": (1 << 1) | (1 << 2),
}
PIPE_CHARS = tuple(PIPE_MASKS)
PIPE_INDEX = {char: index for index, char in enumerate(PIPE_CHARS)}
ALL_PIPES = (1 << len(PIPE_CHARS)) - 1
PORT_CANDIDATES = tuple(
    sum(1 << index for index, mask in enumerate(PIPE_MASKS.values()) if mask & (1 << direction))
    for direction in range(4)
)
NO_PORT_CANDIDATES = tuple(ALL_PIPES ^ ports for ports in PORT_CANDIDATES)


def read_grid(path):
    rows = [line.strip() for line in Path(path).read_text().splitlines()]
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Input must be a non-empty rectangular grid")
    invalid = set("".join(rows)) - set(".#") - set(PIPE_CHARS)
    if invalid:
        raise ValueError(f"Unknown grid characters: {''.join(sorted(invalid))}")
    return rows


def build_neighbors(rows):
    height, width = len(rows), len(rows[0])
    neighbors = []
    for row in range(height):
        for col in range(width):
            neighbors.append(
                [
                    (row + dr) * width + col + dc
                    if 0 <= row + dr < height and 0 <= col + dc < width
                    else -1
                    for dr, dc in DIRECTIONS
                ]
            )
    return neighbors


def initial_domains(rows):
    domains = []
    for char in "".join(rows):
        if char == "#":
            domains.append(0)
        elif char == ".":
            domains.append(ALL_PIPES)
        else:
            domains.append(1 << PIPE_INDEX[char])
    return domains


def revise(domain, neighbor_domain, direction):
    supported = 0
    neighbor_ports = PORT_CANDIDATES[(direction + 2) % 4]
    neighbor_no_ports = NO_PORT_CANDIDATES[(direction + 2) % 4]
    for index, pipe in enumerate(PIPE_MASKS.values()):
        candidate = 1 << index
        if not domain & candidate:
            continue
        compatible = neighbor_ports if pipe & (1 << direction) else neighbor_no_ports
        if neighbor_domain & compatible:
            supported |= candidate
    return supported


def propagate(domains, rows, neighbors):
    flat_grid = "".join(rows)
    queue = deque(index for index, char in enumerate(flat_grid) if char != "#")
    queued = set(queue)

    while queue:
        cell = queue.popleft()
        queued.remove(cell)
        domain = domains[cell]
        for direction, neighbor in enumerate(neighbors[cell]):
            if neighbor == -1 or flat_grid[neighbor] == "#":
                domain &= NO_PORT_CANDIDATES[direction]
            else:
                domain = revise(domain, domains[neighbor], direction)
            if not domain:
                return False

        if domain != domains[cell]:
            domains[cell] = domain
            for neighbor in neighbors[cell]:
                if neighbor != -1 and flat_grid[neighbor] != "#" and neighbor not in queued:
                    queue.append(neighbor)
                    queued.add(neighbor)
    return True


def forced_directions(domain):
    connected = [
        direction
        for direction, ports in enumerate(PORT_CANDIDATES)
        if domain & ports == domain
    ]
    blocked = [
        direction
        for direction, ports in enumerate(PORT_CANDIDATES)
        if not domain & ports
    ]
    return connected, blocked


def is_partial_endpoint(domain):
    connected, blocked = forced_directions(domain)
    return len(connected) == 1


def trace_to_endpoint(start, domains, neighbors):
    connected, _ = forced_directions(domains[start])
    if len(connected) != 1:
        return None

    direction = connected[0]
    cell = neighbors[start][direction]
    entry = (direction + 2) % 4
    visited = {start}

    while cell != -1 and domains[cell]:
        if cell in visited:
            return None
        visited.add(cell)
        domain = domains[cell]

        if domain & (domain - 1):
            if is_partial_endpoint(domain):
                endpoint_directions, _ = forced_directions(domain)
                if endpoint_directions[0] == entry:
                    return cell
            return None

        pipe_index = domain.bit_length() - 1
        pipe_mask = PIPE_MASKS[PIPE_CHARS[pipe_index]]
        if not pipe_mask & (1 << entry):
            return None
        exits = [
            side
            for side in range(4)
            if side != entry and pipe_mask & (1 << side)
        ]
        if len(exits) != 1:
            return None
        direction = exits[0]
        cell = neighbors[cell][direction]
        entry = (direction + 2) % 4

    return None


def direction_between(first, second, neighbors):
    try:
        return neighbors[first].index(second)
    except ValueError:
        return None


def find_loop_closing_edges(domains, rows, neighbors):
    flat_grid = "".join(rows)
    unresolved = sum(
        char != "#" and bool(domain & (domain - 1))
        for char, domain in zip(flat_grid, domains)
    )
    if unresolved <= 2:
        return set()

    endpoints = [
        cell
        for cell, (char, domain) in enumerate(zip(flat_grid, domains))
        if char == "." and is_partial_endpoint(domain)
    ]
    blocked_edges = set()

    for start in endpoints:
        end = trace_to_endpoint(start, domains, neighbors)
        if end is None:
            continue
        direction = direction_between(start, end, neighbors)
        if direction is None:
            continue

        start_domain = domains[start]
        end_domain = domains[end]
        opposite = (direction + 2) % 4
        start_can_connect = bool(start_domain & PORT_CANDIDATES[direction])
        start_can_block = bool(start_domain & NO_PORT_CANDIDATES[direction])
        end_can_connect = bool(end_domain & PORT_CANDIDATES[opposite])
        end_can_block = bool(end_domain & NO_PORT_CANDIDATES[opposite])
        if start_can_connect and start_can_block and end_can_connect and end_can_block:
            blocked_edges.add((start, direction))

    return blocked_edges


def block_edges(domains, blocked_edges, neighbors):
    changed = False
    for cell, direction in blocked_edges:
        neighbor = neighbors[cell][direction]
        opposite = (direction + 2) % 4
        domains[cell] &= NO_PORT_CANDIDATES[direction]
        domains[neighbor] &= NO_PORT_CANDIDATES[opposite]
        if not domains[cell] or not domains[neighbor]:
            return False, changed
        changed = True
    return changed, changed


def verify_single_loop(domains, rows, neighbors):
    flat_grid = "".join(rows)
    active = {cell for cell, char in enumerate(flat_grid) if char != "#"}
    if any(domains[cell] & (domains[cell] - 1) for cell in active):
        raise RuntimeError("Cannot verify a loop while pipe choices remain unresolved")

    start = next(iter(active))
    visited = set()
    stack = [start]
    while stack:
        cell = stack.pop()
        if cell in visited:
            continue
        visited.add(cell)
        pipe_index = domains[cell].bit_length() - 1
        pipe_mask = PIPE_MASKS[PIPE_CHARS[pipe_index]]
        for direction, neighbor in enumerate(neighbors[cell]):
            if not pipe_mask & (1 << direction):
                continue
            if neighbor == -1 or flat_grid[neighbor] == "#":
                raise RuntimeError("Resolved pipe points outside the grid or into a blocked cell")
            neighbor_index = domains[neighbor].bit_length() - 1
            neighbor_mask = PIPE_MASKS[PIPE_CHARS[neighbor_index]]
            if not neighbor_mask & (1 << ((direction + 2) % 4)):
                raise RuntimeError("Resolved pipe connections are not reciprocal")
            stack.append(neighbor)

    if visited != active:
        raise RuntimeError("The resolved pipes form more than one loop")


def solve(rows):
    domains = initial_domains(rows)
    neighbors = build_neighbors(rows)
    if not propagate(domains, rows, neighbors):
        raise RuntimeError("Part 1 propagation found a contradiction")

    iteration = 0
    while True:
        unresolved = sum(
            char != "#" and bool(domain & (domain - 1))
            for char, domain in zip("".join(rows), domains)
        )
        if unresolved == 0:
            verify_single_loop(domains, rows, neighbors)
            return domains, iteration

        blocked_edges = find_loop_closing_edges(domains, rows, neighbors)
        if not blocked_edges:
            raise RuntimeError(
                f"Loop-prevention heuristic stalled with {unresolved} unresolved cells"
            )

        changed, valid = block_edges(domains, blocked_edges, neighbors)
        if not valid or not changed:
            raise RuntimeError("Loop-prevention heuristic produced a contradiction")
        if not propagate(domains, rows, neighbors):
            raise RuntimeError("Propagation found a contradiction after blocking a loop")
        iteration += 1
        print(
            f"Pass {iteration}: blocked {len(blocked_edges)} premature loop edge(s); "
            f"{unresolved} unresolved cell(s) before propagation"
        )


def render(rows, domains):
    result = []
    for index, char in enumerate("".join(rows)):
        if char == "#":
            result.append("#")
        else:
            pipe_index = domains[index].bit_length() - 1
            result.append(PIPE_CHARS[pipe_index])
    width = len(rows[0])
    return ["".join(result[start : start + width]) for start in range(0, len(result), width)]


def score(rows):
    score_map = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    total = 0
    for row, line in enumerate(rows):
        for col, char in enumerate(line):
            if char in score_map:
                total += score_map[char] * (row + 1 + col * 1000)
    return total


def main():
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("inputs") / "inp.txt"
    rows = read_grid(input_path)
    started = perf_counter()
    domains, passes = solve(rows)
    solved_rows = render(rows, domains)
    # print("\n".join(solved_rows))
    print(f"Score: {score(solved_rows)}")
    print(f"Solved in {perf_counter() - started:.3f}s ({passes} heuristic pass(es))")


if __name__ == "__main__":
    main()

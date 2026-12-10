import sys
sys.path.append('..')
import my_parser as p
import utils as u
import heapq as hq

S = p.input_as_string('inputs/inp.txt')

S = S.split('\n\n')

grids = [u.Grid(g.split('\n')) for g in S]

p1 = 1
p2 = 1
for g in grids:
    g.remove('#')
    shelters = g.findall('S')
    robot_starts = g.findall('@')

    dss = [u.bfs(g, shelter) for shelter in shelters]
    available_robots = robot_starts.copy()
    individual_distance_sum = 0
    for distances in dss:
        closest_robot = min(
            (robot for robot in available_robots if robot in distances),
            key=lambda robot: distances[robot],
        )
        individual_distance_sum += distances[closest_robot]
        available_robots.remove(closest_robot)

    p1 *= individual_distance_sum

    # Link each robot to its shelter.
    robots_linked = [None] * len(dss)
    for robot in robot_starts:
        for i, ds in enumerate(dss):
            if robot in ds:
                robots_linked[i] = robot
    
    # The longest individual distance is a lower bound on remaining moves.
    def estimate(positions):
        return max(dss[i][position] for i, position in enumerate(positions))

    start_state = tuple(robots_linked)
    best_steps = {start_state: 0}
    q = [(estimate(start_state), 0, start_state)]
    while q:
        _, steps, robots = hq.heappop(q)
        if steps != best_steps[robots]:
            continue

        if all([g[robot] == 'S' for robot in robots]):
            p2 *= steps
            break

        for mi in range(4):  # up right down left
            new_robots = []
            for robot in robots:
                new_pos = robot.nbs()[mi]
                new_robots.append(new_pos if new_pos in g else robot)
            new_state = tuple(new_robots)

            next_steps = steps + 1
            if next_steps >= best_steps.get(new_state, float('inf')):
                continue

            best_steps[new_state] = next_steps
            priority = next_steps + estimate(new_state)
            hq.heappush(q, (priority, next_steps, new_state),)

print(p1)
print(p2)

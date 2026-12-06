import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

L = p.input_as_lines('inputs/inp.txt')

G = defaultdict(set)
for l in L:
    f, t = l.split('-')
    f = int(f)
    t = t.split(',')
    t = list(map(int, t))

    G[f] ^= set(t)
    for p in t:
        G[p].add(f)


def show(graph):
    max_r = max([el[0] for el in graph.keys()])
    max_c = max([el[1] for el in graph.keys()])
    res = [['0'] * (max_c + 1) for _ in range(max_r + 1)]
    for (r, c), v in graph.items():
        res[r][c] = str(v)
    to_print = ''
    for l in res:
        to_print += ''.join(l)
        to_print += '\n'
    print(to_print)


def map_to_0(graph):
    min_r = min([el[0] for el in graph.keys()])
    min_c = min([el[1] for el in graph.keys()])
    n_graph = {}
    for (r, c), v in graph.items():
        n_graph[(r - min_r, c - min_c)] = v
    return n_graph


def generate_perimeter(G):
    graph = {}
    # start with any corner (2 neighs), then go along side until other corner
    r = 0
    c = 0

    # only look at corners or edges first
    left = set([k for k, v in G.items() if len(v) <= 3])
    cur = sorted(G.items(), key=lambda x: len(x[1]))[0][0]
    left.remove(cur)
    graph = {(r, c): cur}
    dir = (0, -1)  # start going right
    while left:
        neighs = G[cur] & left
        # pick the edges first, then the corners so 3 size over 2 first
        cur = list(neighs)[0]
        r += dir[0]
        c += dir[1]

        graph[(r, c)] = cur
        left.remove(cur)
        # rotate at corner
        if len(G[cur]) == 2:
            dir = (dir[1], -dir[0])

    return map_to_0(graph)


graph = generate_perimeter(G)

# simply step by step fill in the middle part since this is now determined with
# the perimeter
r = 1
c = 1
s = [(r, c)]
seen = set([])
while s:
    r, c = s.pop()
    seen.add((r, c))
    neighs = [(r+1,c), (r-1,c), (r,c+1), (r, c-1)]
    for n in neighs:
        if n not in graph and n not in seen:
            s.append(n)
    # if atleast two neighbours are already in graph:
    if len([n in graph for n in neighs]) >= 2:
        n_ids = [graph[n] for n in neighs if n in graph]
        for id, ns in G.items():
            if len(set(n_ids) & ns) >= 2 and id not in graph.values():
                graph[(r, c)] = id


def find_middle(graph):
    max_r = max([el[0] for el in graph.keys()])
    max_c = max([el[1] for el in graph.keys()])
    min_r = min([el[0] for el in graph.keys()])
    min_c = min([el[1] for el in graph.keys()])

    r_half = max_r // 2 
    c_half = max_c // 2 
    return graph[(r_half, c_half)]

print(find_middle(graph))


# The light with ID 1 goes at coordinates 47,30.
# The light with ID 2 goes at coordinates 29,59.
# The light with ID 3 goes at coordinates 56,35.
one =   (47, 30)  # -18,  29
two =   (29, 59)  #  27, -24
three = (56, 35)  #  9,   5
coords = [one, two, three]


def calc_differences(coords):
    deltas = []
    for (x1, y1), (x2, y2) in zip(coords, coords[1:] + coords[:1]):
        deltas.append((x2 - x1, y2 - y1))        
    return deltas   


def rotate(coord):
    r, c = coord
    return (c, -r)


def flip(coord):
    r, c = coord
    return (-r, c)


def find_orientation(coords, deltas):
    for i in range(4):
        coords = list(map(rotate, coords))
        ds = calc_differences(coords)
        if ds == deltas:
            return (i, 0)
        coords = list(map(flip, coords))
        ds = calc_differences(coords)
        if ds == deltas:
            return (i, 1)
        coords = list(map(flip, coords))
    return (None, None)


current_coords = [(coord, id) for coord, id in graph.items() if id in [1, 2, 3]]
current_coords.sort(key=lambda x: x[1])
current_coords = [coord[0] for coord in current_coords]
deltas = calc_differences(coords)
orientation = find_orientation(current_coords, deltas)


def orient(orientation, coord):
    nrotations, nflips = orientation
    for i in range(nrotations):
        rotate(coord)
    for _ in range(nflips):
        coord = flip(coord)
    return coord


def find_translation(coord1, coord2):
    r1, c1 = coord1
    r2, c2 = coord2
    return (r2 - r1, c2 - c1)


oriented_coord0 = orient(orientation, current_coords[0])
translation = find_translation(oriented_coord0, coords[0])


def translate(translation, coord):
    dr, dc = translation
    r, c = coord
    return r + dr, c + dc


for coord, id in graph.items():
    if id == 2026:
        final_coord = translate(translation, orient(orientation, coord))
        r, c = final_coord
        print(str(r) + ',' + str(c))

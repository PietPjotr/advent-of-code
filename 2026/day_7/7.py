import sys
sys.path.append('..')
import my_parser as p
import numpy as np

OG_L = p.input_as_lines('inputs/inp.txt')

# nodename, location
G = {}
G['X'] = (0, 0)


def midway(coord1, coord2):
    r1, c1 = coord1
    r2, c2 = coord2
    ret = ((r2 + r1) // 2, (c2 + c1) // 2)
    return ret


while 'SHOVEL' not in G:
    previous_count = len(G)
    for line in OG_L:
        parts = line.split()
        node = parts[0]
        if node in G:
            continue
        if parts[2] == 'at':
            G[node] = tuple(map(int, parts[-1].split(',')))
        elif parts[2] == 'between':
            first_endpoint = parts[-3]
            second_endpoint = parts[-1]
            if first_endpoint in G and second_endpoint in G:
                G[node] = midway(G[first_endpoint], G[second_endpoint])
        else:
            dr, dc = map(int, parts[2].split(','))
            reference = parts[-1]
            if reference in G:
                reference_row, reference_column = G[reference]
                G[node] = (reference_row + dr, reference_column + dc)

p1 = G['SHOVEL']
print(str(p1).replace(' ', '')[1:-1])


equations = []
for line in OG_L:
    parts = line.split()
    node = parts[0]

    if parts[2] == 'at':
        terms = {node: 1}
        rhs = tuple(map(int, parts[-1].split(',')))
    elif parts[2] == 'between':
        terms = {
            node: 2,
            parts[-3]: -1,
            parts[-1]: -1,
        }
        rhs = (0, 0)
    else:
        dr, dc = map(int, parts[2].split(','))
        terms = {node: 1, parts[-1]: -1}
        rhs = (dr, dc)
    equations.append((terms, rhs))

names = sorted({name for terms, _ in equations for name in terms})
columns = {name: column for column, name in enumerate(names)}
matrix = np.zeros((len(equations), len(names)))
right_hand_sides = np.zeros((len(equations), 2))

for row, (terms, rhs) in enumerate(equations):
    for name, coefficient in terms.items():
        matrix[row, columns[name]] = coefficient
    right_hand_sides[row] = rhs

solution = np.linalg.lstsq(matrix, right_hand_sides, rcond=None)[0]
print(str(tuple(map(int, solution[columns['X']]))).replace(' ', '')[1:-1])

import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

G = p.input_as_grid('inputs/inp.txt')
G = u.Grid(G)


def add_connection(pos, char, links):
    if char == '|':
        links[pos] = [u.Pos(pos.r - 1, pos.c), u.Pos(pos.r + 1, pos.c)]
    elif char == '-':
        links[pos] = [u.Pos(pos.r, pos.c - 1), u.Pos(pos.r, pos.c + 1)]
    elif char == 'F':
        links[pos] = [u.Pos(pos.r + 1, pos.c), u.Pos(pos.r, pos.c + 1)]
    elif char == '7':
        links[pos] = [u.Pos(pos.r + 1, pos.c), u.Pos(pos.r, pos.c - 1)]
    elif char == 'L':
        links[pos] = [u.Pos(pos.r - 1, pos.c), u.Pos(pos.r, pos.c + 1)]
    elif char == 'J':
        links[pos] = [u.Pos(pos.r - 1, pos.c), u.Pos(pos.r, pos.c - 1)]


# inlist to opposite and to connection
map = {
    '1100': ('7', 'L'),
    '1010': ('-', '|'),
    '1001': ('F', 'J'),
    '0110': ('J', 'F'),
    '0101': ('|', '-'), 
    '0011': ('L', '7'),
    }


# find all the links:
links = {}
for pos, char in G.items():
    add_connection(pos, char, links)

added = True
while added:
    added = False
    for pos, char in G.items():
        if char != '.':
            continue
        # look in all directions and if 2 are determined
        # or there are only 2 valid connections, add the 
        # corresponding character
        connections = []
        invalid = []
        neighs = pos.nbs()
        for neigh in neighs:
            if neigh not in G:
                invalid.append(neigh)
            elif neigh in links and pos not in links[neigh]:
                invalid.append(neigh)
            elif G[neigh] == '#':
                invalid.append(neigh)
            elif neigh in links and pos in links[neigh]:
                connections.append(neigh)

        if len(connections) == 2 or len(invalid) == 2:
            added = True
            conlist = ''.join(str(int(neigh in connections)) for neigh in pos.nbs())
            invallist = ''.join(str(int(neigh in invalid)) for neigh in pos.nbs())
            idx = 0 if len(invalid) == 2 else 1

            curlist = [invallist, conlist][idx]
            if not curlist in map:
                print("WTF is going on")
                G.show()
                print(pos, char, curlist)
                quit()

            new_char = map[curlist][idx]
            G[pos] = new_char
            add_connection(pos, new_char, links)

# G.show()


# | takes 2 microseconds to print.
# - takes 3 microseconds to print.
# F takes 5 microseconds to print.
# 7 takes 7 microseconds to print.
# L takes 11 microseconds to print.
# J takes 13 microseconds to print. 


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

print(calc_score(G))

# there is only one way to do this...
# so simply add any possible connection until we have 
# placed all the connections and check if there is only one loop?
# aka walk across the entire ciruit and check if we have visited all
# positions?

# recursive dp
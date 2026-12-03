"""
Idea is to first isolate the hashes, this helps efficiency. Then for finding 
the squares: go through all pairs of hashes (trees), calculate their difference,
keep rotating the difference by 90 degrees clockwise, if we get 4 distinct hashes
in our grid we have a square (either normal or rotated). Then filter out the 'normal'
squares for part 1 by checking if this delta (difference) has either row or col = 0.
"""

import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

G = p.input_as_grid('inputs/inp.txt')
G = u.Grid(G)

G.remove('.')


def rotate(p):
    r, c = p
    return u.Pos(c, -r) 


p1seen = set()
p2seen = set()
for i, (k1, v1) in enumerate(sorted(G.items())):
    for k2, v2 in sorted(G.items())[i+1:]:
        delta = k2 - k1
        delta = rotate(delta)
        k3 = k2 + delta
        if k3 in G:
            delta = rotate(delta)
            k4 = k3 + delta
            if k4 in G and k4 not in (k1, k2, k3):
                key = tuple(sorted([k1, k2, k3, k4]))
                if delta.r == 0 or delta.c == 0:
                    p1seen.add(key)
                p2seen.add(key)

print(len(p1seen))
print(len(p2seen))

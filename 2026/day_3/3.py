import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

G = p.input_as_grid('inputs/inp.txt')
G = u.Grid(G)

G.remove('.')

# go through all the hashes, and look for all the other hashes and go in a circle to see 
# if we can create a square, only have to go one way, cus wwe will always check the first pair
# of a square 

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

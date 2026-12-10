import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

OG_L = p.input_as_lines('inputs/inp.txt')

# nodename, location
G = {}
G['X'] = (0, 0)
L = OG_L


def midway(coord1, coord2):
    r1, c1 = coord1
    r2, c2 = coord2
    ret = ((r2 + r1) // 2, (c2 + c1) // 2)
    return ret

i = -1
while len(G) < 500:
    l = L[i % len(L)]
    i += 1
    print(len(G), len(L), len(OG_L))
    l = l.split()
    node = l[0]
    if l[2] == 'at':
        if node in G:
            # here we could check if the location actually matches
            continue
        coord = l[-1].split(',')
        coord = [int(c) for c in coord]
        G[node] = coord
    elif l[2] == 'between':
        n1 = l[-1]
        n2 = l[-3]
        if sum([1 if n in G else 0 for n in [node, n1, n2]]) <= 1:
            continue
        elif node in G and (n1 in G or n2 in G):
            # we can find the other one. 
            if n1 in G:
                neigh = n1
                neigh2 = n2
            elif n2 in G:
                neigh = n2
                neigh2 = n1
            rnode, cnode = G[node]
            rneigh, cneigh = G[neigh]
            dr = rnode - rneigh
            dc = cnode = cneigh
            rneigh2 = rnode + dr
            cneigh2 = cnode + dc
            G[neigh2] = (rneigh2, cneigh2)
        elif node not in G and n1 in G and n2 in G:
            coordn1 = G[n1]
            coordn2 = G[n2]
            G[l[0]] = midway(coordn1, coordn2)
    elif ',' in l[2]:
        n = l[-1]
        if node not in G and n not in G:
            continue
        diff = l[2].split(',')
        dr = eval(diff[0])
        dc = eval(diff[1])
        if n in G:
            nr, nc = G[n]
            G[node] = (nr + dr, nc + dc)
        elif node in G:
            cr, cc = G[node]
            G[n] = (cr - dr, cc - dc)


# print(G['SHOVEL'])
for k, v in G.items():
    print(k, v)

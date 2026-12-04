import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

L = p.input_as_lines('inputs/inp.txt')
L2 = [''.join(L)]


colors = 'roygbv'


def find_instructions(lines):
    n_instructions = 0
    for _, l in enumerate(lines):
        for j in range(1, len(l)+1):
            subs = [[] for _ in range(j)]
            for k, char in enumerate(l):
                subs[k % j].append(char)
            if all(len(set(g) - set('?')) <= 1 for g in subs):
                n_instructions += j
                break
        
    return n_instructions

print(find_instructions(L))
print(find_instructions(L2))

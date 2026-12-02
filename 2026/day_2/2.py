import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

S = p.input_as_string('inputs/inp.txt')
Ss = ''.join(sorted(S, key=lambda x: 'rvbgyo'.index(x)))


def calc_d(inp):
    cs = 'roygbv'
    d = 0
    ii = 0

    for char in inp:
        d += 1
        ii = (ii + 1) % 6
        while cs[ii] != char:
            ii = (ii + 1) % 6
            d += 1

    return d  


print(calc_d(S))
print(calc_d(Ss))
import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

L = p.input_as_lines('inputs/inp.txt')

ids = [int(el) for el in L]
idsu = set(ids)

counts = {id: ids.count(id) for id in idsu}
scounts = sorted(counts.items(), key=lambda x:x[1], reverse=True)

p1 = scounts[0][0] * scounts[1][0] * scounts[2][0]
print(p1)

p2 = scounts[-1][0] * scounts[-2][0] * scounts[-3][0]
print(p2)

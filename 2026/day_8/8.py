import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

L = p.input_as_lines('inputs/inp.txt')

seed = L[0].split(': ')[-1]
start = int(L[1].split(': ')[-1])
length = int(L[2].split(': ')[-1])


def generate(seed, steps):
    res = seed
    i = 0
    for i in range(steps):
        substring = res[i:2*i + 1]
        res += substring[::-1]
    return res


def find_letter(idx):
    S = len(seed)
    inverse_floor = lambda x: int((-1 + (8*x - 8*S)**0.5) // 2)
    n_its_floor = inverse_floor(idx)

    # decide the iterations needed to get the length of the string
    sub_its = inverse_floor(n_its_floor)

    # generate the helper string with length 2 * sub_its
    its_helper = inverse_floor(2*n_its_floor) + 2
    helper_string = generate(seed, its_helper)  # just to make sure the string is long enough
    delta = idx - (S + (n_its_floor ** 2 + n_its_floor) // 2)
    
    # from the helper string take only the part that got added at that iteration
    sub_helper_string = helper_string[n_its_floor: 2*n_its_floor + 1]  # -1 + 1 floor + idx correction
    
    # index the flipped way (since the string got reversed)
    letter = sub_helper_string[len(sub_helper_string) - delta]  
    return letter



p1 = ''.join([find_letter(i) for i in range(start, start + length)])
print(p1)

p2d = 100000000000000
start += p2d
p2 = ''.join([find_letter(i) for i in range(start, start + length)])
print(p2)

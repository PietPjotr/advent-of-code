import sys
import math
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


def rec(nth):
    nth -= len(seed)
    # base case:
    if nth < 1:
        return seed[nth - 1]

    # calculate from with iteration the nth number came
    inverse_floor = lambda x: math.ceil((-1 + (1 + 8*x)**0.5) / 2)
    ith = inverse_floor(nth)

    # calculate how far in this iteration it was
    delta = nth - ((ith - 1) ** 2 + (ith - 1)) // 2
        
    # flip the delta. actual end n = 2*ith - 1 but delta is always atleast 1 
    # so that compensates
    new_nth = 2*ith - delta  
    return rec(new_nth)


p1 = ''.join([rec(i) for i in range(start, start + length)])
print(p1)

start += 100000000000000
p2 = ''.join([rec(i) for i in range(start, start + length)])
print(p2)

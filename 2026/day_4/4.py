"""
First thing I tried was simply brute forcing all possibilities. This 
worked quite well and was simple, except then came part 2. Rewrote that 
first mess into this way cleaner code. Wanted some inspiration first because
I couldn't quite figure out how to do it. Then saw an animation on reddit
showing the folding of the strings onto eachother into a grid and checking
if all the columns either are the same letter (color) or a question mark.
Implemented this and now it's way clearner and actually quite simple. Was 
a bit of a struggle and didn't fully figure it out myself though.
"""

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

# 100 000 000 000 000
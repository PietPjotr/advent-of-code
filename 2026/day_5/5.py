"""
Went quite well. Almost all commands worked immediately
without needing any debugging. Only the replace one I messed something
up with. Second part to a minute to understand how to but then I figured
simple dfs/bfs would probably do the trick. Was smooth sailing from there
on out.
"""

import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict


cmds = p.input_as_string('inputs/inp.txt').split()


def f(inp, cmd):
    c = cmd
    c = c.replace('[', '')
    c = c.replace(']', '')
    s = inp

    if len(c) == 1:
        if s == '0':
            s = c
        else:
            s += c
    elif '*' in c:
        s = str(int(int(s) * int(c[-1])))
    elif '/' in c:
        s = str(int(int(s) / int(c[-1])))
    elif '->' in c:
        f = c[0]
        t = c[-1]
        if s == '0':
            s = t
        else:
            s = s.replace(f, t)
    elif c == 'oct':
        s = oct(int(s)).replace('0o', '')
    elif c == 'bksp':
        if len(s) == 1:
            s = '0'
        else:
            s = s[:-1]
    return s


s = [('0', 0)]
seen1 = set([])
seen2 = set([])
while s:
    ss, its = s.pop(0)

    # part 1 keep below 3 commands
    if its <= 3:
        seen1.add(ss)
    if ss in seen2 or len(ss) > 4:
        continue
    seen2.add(ss)
    for cmd in cmds:
        s.append((f(ss, cmd), its + 1))

print(sum(map(int, seen1)))
print(sum(map(int, seen2)))

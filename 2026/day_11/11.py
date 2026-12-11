import sys
sys.path.append('..')
import my_parser as p
import utils as u
from collections import defaultdict

L = p.input_as_lines('inputs/inp.txt')

acc = 2026

for line in L:
    to_eval = line.split(' = ')[-1]
    if 'if' in to_eval:
        to_eval += ' else acc'
    acc = eval(to_eval)
print(acc)


# Go backwards, storing inclusive ranges instead of individual values.
acc = [(2026, 2026)]
for i, line in enumerate(reversed(L)):
    expression, _, condition = line.split(' = ')[-1].partition(' if ')
    var1, op, var2 = expression.split()
    previous_ranges = []

    for lo, hi in acc:
        if var1 == 'acc':
            constant = int(var2)
            previous_lo, previous_hi = (
                (lo - constant, hi - constant)
                if op == '+'
                else (lo + constant, hi + constant)
            )
        else:
            constant = int(var1)
            previous_lo, previous_hi = (
                (lo - constant, hi - constant)
                if op == '+'
                else (constant - hi, constant - lo)
            )

        if not condition:
            previous_ranges.append((previous_lo, previous_hi))
            continue

        _, comparison, threshold = condition.split()
        threshold = int(threshold)
        if comparison == '<':
            taken_hi = min(previous_hi, threshold - 1)
            if previous_lo <= taken_hi:
                previous_ranges.append((previous_lo, taken_hi))
            skipped_lo = max(lo, threshold)
            if skipped_lo <= hi:
                previous_ranges.append((skipped_lo, hi))
        else:
            taken_lo = max(previous_lo, threshold + 1)
            if taken_lo <= previous_hi:
                previous_ranges.append((taken_lo, previous_hi))
            skipped_hi = min(hi, threshold)
            if lo <= skipped_hi:
                previous_ranges.append((lo, skipped_hi))

    acc = []
    for lo, hi in sorted(previous_ranges):
        if acc and lo <= acc[-1][1] + 1:
            acc[-1] = (acc[-1][0], max(acc[-1][1], hi))
        else:
            acc.append((lo, hi))

print(f'Possible starting inputs: {sum(hi - lo + 1 for lo, hi in acc)}')
# print(acc)

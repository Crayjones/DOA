"""Brute force (Kenny): try every order and keep the one with the lowest average wait."""

from itertools import permutations

def brute_force(jobs):
    """Take a list of burst times, return job indices in the order they run.

    Takes input Burst time (second it takes for CPU to finish) and outputs 
    list of job index ordered by least to greatest in time compilation.
    
    Example:
        brute_force([8, 2, 5])  -> [1, 2, 0]   (avg wait 3, the optimum)
        brute_force([])         -> []
        brute_force([5])        -> [0]

    Must return an order with the lowest possible average wait. Ties may be
    in any order. Hint: itertools.permutations(range(len(jobs))).
    """
    n = len(jobs)
    if n == 0:
        return []

    best_order = None
    best_wait = None

    for order in permutations(range(n)):
        wait = total_wait(jobs, order)
        if best_wait is None or wait < best_wait:
            best_wait = wait
            best_order = order

    return list(best_order)


def total_wait(jobs, order):
    clock = 0
    total = 0
    for i in order:
        total += clock
        clock += jobs[i]
    return total

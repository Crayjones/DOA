"""Genetic algorithm (Rolan). Use random.Random(seed) so runs repeat."""


def genetic(jobs, seed=0):
    """Take a list of burst times, return job indices in the order they run.

    Takes input Burst time (second it takes for CPU to finish) and outputs 
    list of job index ordered by least to greatest in time compilation.
    
    Example:
        genetic([8, 2, 5], seed=0)  -> [1, 2, 0]   (avg wait 3, ideally)
        genetic([])                 -> []
        genetic([5])                -> [0]

    Must always return a valid order (each index exactly once). It may be
    suboptimal. The same seed must give the same result.
    """
    raise NotImplementedError

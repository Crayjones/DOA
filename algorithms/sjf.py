"""Shortest Job First (Cameron): run jobs from shortest to longest."""


def sjf(jobs):
    """Take a list of burst times, return job indices in the order they run.

    Takes input Burst time (second it takes for CPU to finish) and outputs 
    list of job index ordered by least to greatest in time compilation.
    
    Example:
        sjf([8, 2, 5])  -> [1, 2, 0]   (avg wait 3)
        sjf([])         -> []
        sjf([5])        -> [0]

    Return indices, not burst times, and don't modify `jobs`.
    """
    # Sort the job indices by burst time, shortest first. Python's sort is
    # stable, so jobs with equal burst times keep their original order.
    return sorted(range(len(jobs)), key=lambda i: jobs[i])

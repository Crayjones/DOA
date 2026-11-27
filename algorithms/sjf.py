"""Shortest Job First (Cameron): run jobs from shortest to longest."""


def sjf(jobs):
    """Take a list of burst times, return job indices in the order they run.

    Takes input Burst time (second it takes for CPU to finish) and outputs 
    list of job index ordered by least to greatest in time compilation.
    
    Example:
        sjf([8, 2, 5])  -> [1, 2, 0]   (avg wait 3)
        sjf([])         -> []
        sjf([5])        -> [0]

    Return arr, not burst times.
    """
    return merge_sort(list(range(len(jobs))), jobs)


def merge_sort(indices, jobs):
    """Sort job indices by burst time, shortest first. O(n log n).

    Splits the list in half, sorts each half, then merges the two
    sorted halves.
    """
    if len(indices) <= 1:
        return indices

    middle = len(indices) // 2
    left = merge_sort(indices[:middle], jobs)
    right = merge_sort(indices[middle:], jobs)
    return merge(left, right, jobs)


def merge(left, right, jobs):
    """Combine two sorted lists of indices into one sorted list."""
    merged = []
    i = j = 0

    # Repeatedly take whichever front index has the shorter burst time.
    # Using <= keeps ties in their original order (a stable sort).
    while i < len(left) and j < len(right):
        if jobs[left[i]] <= jobs[right[j]]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # One side is used up; the rest of the other side is already sorted.
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

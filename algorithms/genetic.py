"""Genetic algorithm (Rolan). Use random.Random(seed) so runs repeat.

Encoding: one schedule is stored as random keys, one number in [0, 1) per
job. The jobs are read out in increasing order of their key, so the job with
the smallest key runs first. Any list of keys decodes to a valid schedule
(each job exactly once), and because the chromosome is just a list of
numbers, it can be crossed over and mutated like a real-valued one.

Each generation:
  1. keep the ELITE_COUNT best chromosomes unchanged,
  2. pick two parents by tournament selection (the better of a few at random),
  3. combine them with uniform crossover (each key from one parent or the other),
  4. sometimes nudge a few of the child's keys (mutation).

The fitness of a chromosome is the total waiting time of the schedule it
decodes to; lower is better. Nowhere does the algorithm assume that shortest
first is best, so the quality of its answer is a real result, not a copy of
SJF.
"""

import random

POPULATION_SIZE = 40    # chromosomes alive in each generation
GENERATIONS = 300       # how many rounds of breeding to run
TOURNAMENT_SIZE = 3     # chromosomes compared when choosing one parent
ELITE_COUNT = 2         # best chromosomes copied unchanged to the next generation
MUTATION_RATE = 0.3     # chance that a child is mutated at all
MUTATION_SHARE = 0.05   # share of the keys changed in a mutated child
MUTATION_STEP = 0.15    # size (standard deviation) of one such change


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
    n = len(jobs)
    if n < 2:
        return list(range(n))

    rng = random.Random(seed)

    # Start from random keys, so the answer comes from the search itself.
    population = [[rng.random() for _ in range(n)]
                  for _ in range(POPULATION_SIZE)]
    fitness = [total_wait(jobs, decode(chromosome)) for chromosome in population]

    for _ in range(GENERATIONS):
        # Best first; ties keep the order they were created in, so the run
        # is fully determined by the seed.
        ranking = sorted(range(POPULATION_SIZE), key=lambda k: fitness[k])
        next_population = [list(population[k]) for k in ranking[:ELITE_COUNT]]
        next_fitness = [fitness[k] for k in ranking[:ELITE_COUNT]]

        while len(next_population) < POPULATION_SIZE:
            first = tournament(population, fitness, rng)
            second = tournament(population, fitness, rng)
            child = crossover(first, second, rng)
            mutate(child, rng)
            next_population.append(child)
            next_fitness.append(total_wait(jobs, decode(child)))

        population, fitness = next_population, next_fitness

    best = min(range(POPULATION_SIZE), key=lambda k: fitness[k])
    return decode(population[best])


def decode(chromosome):
    """Turn a list of keys into a schedule: jobs in increasing key order."""
    return sorted(range(len(chromosome)), key=lambda job: chromosome[job])


def total_wait(jobs, order):
    """Sum of the waiting times of every job in order (lower is better).

    The job in position p is waited on by every job after it, so one pass
    over the schedule is enough: O(n).
    """
    clock = 0
    total = 0
    for i in order:
        total += clock
        clock += jobs[i]
    return total


def tournament(population, fitness, rng):
    """Pick one parent: the fittest of TOURNAMENT_SIZE random chromosomes."""
    contestants = rng.sample(range(len(population)), TOURNAMENT_SIZE)
    winner = min(contestants, key=lambda k: fitness[k])
    return population[winner]


def crossover(first, second, rng):
    """Uniform crossover: each key of the child comes from one parent."""
    return [first[i] if rng.random() < 0.5 else second[i]
            for i in range(len(first))]


def mutate(chromosome, rng):
    """With probability MUTATION_RATE, nudge a few of the child's keys.

    Each key stays in [0, 1]; changing a key can move its job anywhere in
    the schedule, and the result is still a valid schedule.
    """
    if rng.random() >= MUTATION_RATE:
        return

    changed = max(1, int(len(chromosome) * MUTATION_SHARE))
    for i in rng.sample(range(len(chromosome)), changed):
        key = chromosome[i] + rng.gauss(0, MUTATION_STEP)
        chromosome[i] = min(1.0, max(0.0, key))

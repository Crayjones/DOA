# References

All sources below are free to read online.

## Sources

Arpaci-Dusseau, R. H., & Arpaci-Dusseau, A. C. (2018). *Scheduling: Introduction*.
In *Operating Systems: Three Easy Pieces*.
<https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf>
Explains why Shortest Job First is optimal for average turnaround time when
all jobs arrive at the same time. Each job's waiting time is its turnaround
time minus its own fixed run time, so SJF also gives the lowest average
waiting time. This is why SJF is our optimal baseline.

Morin, P. (2013). *Open Data Structures* (Python edition), Section 11.1.1:
Merge-Sort. <https://opendatastructures.org/ods-python/11_1_Comparison_Based_Sorti.html>
Source for merge sort, which our SJF implementation uses to sort jobs in
O(n log n) time.

Li, D.-C., Hsu, P.-H., & Chang, C.-C. (2014). A genetic algorithm-based approach
for single-machine scheduling with learning effect and release time.
*Mathematical Problems in Engineering*, 2014, Article 249493. Open access.
<https://doi.org/10.1155/2014/249493>
Shows how a genetic algorithm can represent a single-machine schedule as a
permutation of jobs and evolve it, which guided our genetic algorithm design.

## Dataset

Feitelson, D. G., Tsafrir, D., & Krakov, D. (2014). Experience with using the
Parallel Workloads Archive. *Journal of Parallel and Distributed Computing*,
74(10), 2967–2982. Free PDF: <https://dants.github.io/papers/pwaexp-jpdc-2014.pdf>
Archive: <https://www.cs.huji.ac.il/labs/parallel/workload/>
Source of our real-world job run times. The archive asks users to cite this
paper. We use the SDSC-SP2-1998-4.2-cln log and take only each job's positive
run time (field 4 of the Standard Workload Format).
The log was provided by the HPC Systems group of the San Diego Supercomputer
Center (copyright 2000 The Regents of the University of California); its
copyright notice is kept in `datasets/real/NOTICE.txt`, as the log's usage
terms require.

## Software and dependencies

- Python 3 standard library (`argparse`, `csv`, `json`, `random`,
  `time`, `unittest`, `gzip`, `urllib`) for the algorithms, data, tests,
  and benchmark.
- Matplotlib (<https://matplotlib.org>), used only by `visualize.py` to draw
  the graphs.
- All three scheduling algorithms are our own code. No third-party
  scheduling or sorting libraries are used.

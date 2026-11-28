CPU Job Scheduling: Research Proposal
Kenny, Cameron, and Rolan
1. Problem
Our project will compare ways to schedule CPU jobs on a single processor. Each job has an execution time, and the scheduler decides which job runs first. Our input will be a set of jobs and their execution times. For this study, we will assume all jobs are available at the start, execution times are known, and jobs run to completion without interruption. We will also ignore context-switching overhead and CPU throttling so we can focus on the scheduling algorithms.
A valid schedule must execute every job exactly once; the jobs do not have to stay in the order they were received. A better schedule has a lower average waiting time, meaning jobs spend less time waiting before they begin. We want to minimize average waiting time rather than the total time needed to finish all jobs, since reordering jobs on one processor does not change the total required CPU time.
For example, three CPU jobs take 8, 2, and 5 seconds to complete. By scheduling the shorter jobs first, we can reduce the average waiting time from 6 seconds to 3 seconds without changing the total execution time. This shows how job scheduling can improve efficiency.
2. Why This Problem?
We chose this problem because Rolan is interested in processors and hopes to work for MediaTek. Kenny likes to go with the flow and said “why not?” Cameron likes.
Scheduling is especially interesting for mobile devices, where people expect apps to respond quickly. It also connects to our interest in computer hardware and operating systems. Studying scheduling will help us understand why some jobs wait longer than others and whether finding a better schedule is worth the extra time an algorithm spends calculating it.
3. Brute-Force Approach
Brute force will try every possible order of jobs. For each order, we will calculate the average waiting time and select the schedule with the lowest value. For n jobs on a single processor, there are n! possible schedules. For example, 10 jobs would have 3,628,800 possible orders.
Since calculating the average waiting time for one schedule takes O(n) time, checking every possible schedule would take O(n × n!) time. This makes brute force impractical for larger numbers of jobs. However, it guarantees the best solution for smaller inputs, which we can use to compare against the other algorithms.
5. Proposed Third Algorithm
Our third algorithm will be the greedy method Shortest Job First (SJF). It sorts the jobs by execution time and runs the shortest one first. This is appropriate because finishing short jobs first reduces the average time jobs spend waiting. Unlike brute force, SJF does not test every possible order; sorting takes O(n log n) time. Under the assumptions in our project, SJF produces the minimum average waiting time. That makes it both a fast scheduler and a useful benchmark for our results.
6. Research Question
As the number of CPU jobs increases, how do brute force, Shortest Job First, and a genetic algorithm compare in the time needed to find a schedule, and how often does the genetic algorithm find a schedule as good as the optimal one?
7. Experimental Plan
We plan to implement all three algorithms in Python and test them on identical sets of jobs. We will generate synthetic job lists with short, medium, and long execution times using fixed random seeds so that our tests can be repeated. We also plan to use sample job runtimes from the public Parallel Workloads Archive. Because that archive includes workloads from parallel systems, we will use only the positive job-duration values as test inputs and treat those selected jobs as if they arrived together at one processor. We will not claim the traces represent a typical desktop CPU workload.
We will increase the number of jobs and record each algorithm's computation time, number of schedules or fitness evaluations checked, and the average waiting time of its final schedule. We will compare solution quality against SJF and the brute-force optimum on small inputs, including the genetic algorithm's error from the optimum. Because the genetic algorithm is random, we will run it multiple times per test set and report averages and how often it reaches the optimal result. We will limit brute-force tests once the number of possibilities becomes impractical. These comparisons should show not just whether the algorithms work, but how their runtime and accuracy change as the problem grows.
8. Expected Challenges
One challenge is the large search space. Brute force must check n! orders, which will limit the size of the inputs we can test. A second challenge is keeping genetic algorithm schedules valid: each schedule must contain every job once, without duplicates or omissions. Another challenge is comparing a randomized genetic algorithm fairly against deterministic methods. We will use the same job lists, repeat genetic-algorithm trials, and report variation rather than relying on a single run.
Another challenge is being able to resist the urge to fight each other to the death. 
9. Sources
Arpaci-Dusseau, R. H., & Arpaci-Dusseau, A. C. (2018). Scheduling: Introduction. Operating Systems: Three Easy Pieces.
https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf

Feitelson, D. G. (n.d.). Parallel Workloads Archive (public job traces and Standard Workload Format).
https://www.cs.huji.ac.il/labs/parallel/workload/

Li, D.-C., Hsu, P.-H., & Chang, C.-C. (2014). A genetic algorithm-based approach for single-machine scheduling with learning effect and release time. Mathematical Problems in Engineering, 2014, Article 249493.
https://doi.org/10.1155/2014/249493

10. Group Expectations
Kenny will implement brute force (brute forcing it everywhere), Cameron will implement the greedy SJF algorithm (greedying it everywhere), and Rolan will implement the genetic algorithm (rolan is locked in and will not be “ing it everywhere”). Everyone will help check results, compare performance, and write the final analysis. We will meet every Thursday from 10:00 to 11:00 a.m. and communicate through Discord between meetings. We will discuss disagreements and try to reach a shared decision; if we cannot agree, we will decide by majority vote. Members should let the group know early if they are having trouble completing their part.


# CSC 2400 — Design of Algorithms
## Undergraduate Research Project: Final Presentation Requirements

**Format:** Science-fair-style research presentation, with college-level technical analysis  
**Presentation length:** 10–12 minutes, followed by 3–5 minutes of questions  
**Submission:** Presentation slides (PDF or PowerPoint) 
**Total:** 100 points

## The Big Idea

Think back to a middle school science fair: you had a question, a hypothesis, an experiment, results, and a conclusion. **Your final project presentation should follow that same easy-to-follow story**, but the evidence and explanations must meet college-level computer science expectations.

You are not presenting three unrelated programming assignments. You are investigating **one computational problem using three different algorithms**:

1. Brute force
2. A genetic algorithm
3. Your chosen third algorithm

Your audience should leave understanding the problem, why your algorithms behave differently, and what your experiments actually demonstrate.

## Required Presentation Sections

### 1. Title and Research Team

Include:

- Your project title and computational problem.
- Names of all group members.
- Course: CSC 2400 — Design of Algorithms.
- A link or QR code to your GitHub repository.

Give the presentation a descriptive title. For example, *Comparing Brute Force, Genetic Algorithms, and Dynamic Programming for Number Partitioning* is more informative than *Algorithms Project*.

### 2. The Question (Problem Statement)

State **exactly what problem you are trying to solve**.

Explain:

- The inputs and valid outputs.
- The constraints of a valid solution.
- What makes one solution better than another.
- Whether you are minimizing or maximizing something.
- Why this problem matters or where it occurs.

**Show one small, concrete example.** Use a picture, graph, short input/output example, or quick demonstration so the audience understands the problem before you discuss algorithms.

### 3. Background Research

Explain what your research uncovered before you began implementing algorithms.

- What is already known about the problem?
- What makes this problem computationally interesting or difficult?
- What established techniques or research influenced your implementations?
- What did you learn from at least two credible sources?

Include citations on the relevant slides and a references slide at the end. **Listing sources without explaining their relevance is not sufficient.**

### 4. Hypothesis (Your Prediction)

Before showing results, state what you expected to happen.

Your hypothesis should be **specific and testable**. For example:

> We predict that brute force will provide optimal solutions for small inputs but become impractical as input size increases. We expect our third algorithm to be faster on larger inputs, while the genetic algorithm may trade solution quality for runtime.

Adjust this statement to fit your actual project. You are **not graded on whether your hypothesis was correct**. You are graded on whether it was reasonable and whether you test it fairly.

### 5. Materials and Methods (The Three Algorithms)

This is the technical heart of the presentation. Explain **how each algorithm works for your specific problem**, not merely its textbook definition.

**Brute force**

- What possible solutions does it examine?
- How does it evaluate and compare solutions?
- Does it guarantee an optimal solution? Why?
- What is its theoretical time complexity, if you can meaningfully characterize it?

**Genetic algorithm**

- How is one candidate solution represented?
- What is the fitness function?
- How do selection, crossover, and mutation work?
- What parameters did you use (population size, generations, mutation rate, etc.)?
- When does the algorithm stop?

**Third algorithm**

- Name your approach and explain its key decision or recurrence.
- Explain why it is appropriate for your problem.
- Does it guarantee an optimal result? Under what assumptions?
- Give its time complexity when applicable.

For **each algorithm**, include a short visual, pseudocode excerpt, or worked example. Do **not** fill your slides with screenshots of entire source files. Your source code belongs in the repository.

### 6. Experimental Setup (A Fair Test)

Explain how you compared the algorithms so that another student could reproduce your work.

Include:

- The hardware and software environment, including programming language.
- How test inputs were created or obtained.
- The range of input sizes or levels of difficulty.
- Which inputs were shared across all algorithms.
- The number of trials performed for each condition.
- How randomness was handled (for example, multiple seeds or repeated trials).
- Which measurements you collected and how they were measured.

**Keep runtime and solution quality separate.** A fast solution is not necessarily a good solution, and a good solution is not necessarily fast.

If some inputs were too large for brute force, explain how you established a stopping limit and how you handled those cases fairly.

### 7. Results (What Happened?)

Present the actual evidence from your experiments.

Include **at least two meaningful visualizations**:

1. A comparison of runtime, operations, or another measure of computational effort.
2. A comparison of solution quality, optimality gap, success rate, or another measure relevant to your problem.

For every graph:

- Give it a clear title.
- Label both axes and include units.
- Identify the algorithms clearly.
- Explain whether values show a single run, average, median, or another summary.
- Make text large enough to read from the back of the room.

If an algorithm always produces an optimal solution, you may demonstrate this with a correctness metric or provide another useful comparison rather than manufacturing differences.

**Do not claim your results show something your data does not support.** Include failures, outliers, and limitations when relevant.

### 8. Discussion (Why Did That Happen?)

This section is what makes the project college-level rather than simply a demonstration.

Interpret your results:

- Which algorithm performed best, and **according to which metric**?
- Did your findings support your hypothesis?
- How do the observations relate to theoretical runtime or algorithm design?
- What trade-offs did you observe between speed, solution quality, memory, and reliability?
- Were there surprising results or cases where an algorithm struggled?
- How might implementation choices or the test environment have affected the outcome?

You should be able to distinguish **what you measured** from **what you infer**.

### 9. Conclusion (What Did You Learn?)

Summarize your findings in two or three clear takeaways.

Answer the original research question directly. Identify any important limitations, and explain one realistic next step you would pursue if you had more time.

Avoid conclusions like *“Algorithm A is the best.”* Instead, say **when**, **why**, and **under what conditions** it performed best.

### 10. References and Repository

Provide citations for outside research, datasets, code libraries, and resources used.

End with a link or QR code to your project repository. The repository should contain the implementations, run instructions, test inputs, and results that support your presentation.

## Suggested Slide Sequence

You can organize your slides differently, but this is a useful starting point:

1. Title and team
2. Research question and problem example
3. Background and hypothesis
4. Brute-force approach
5. Genetic algorithm approach
6. Third algorithm approach
7. Experimental setup
8. Runtime results
9. Solution-quality results
10. Discussion and trade-offs
11. Conclusion and future work
12. References and GitHub repository

You may use extra slides if necessary, but prioritize clear explanations over cramming in every detail.

## Presentation Expectations

- **All team members must speak** and demonstrate familiarity with the overall project, not only the algorithm they personally implemented.
- Use understandable explanations before introducing specialized terminology.
- **Do not read paragraphs directly from your slides.**
- Prefer diagrams, plots, and short examples over walls of text.
- Practice enough to finish within the time limit.
- Be prepared to explain your algorithm choices, defend your comparisons, and answer questions about your code and results.
- You may briefly demonstrate your software, but **a live demo does not replace experimental results**. Have screenshots or recorded output ready in case the demo fails.

## Grading Rubric — 100 Points

### Problem, Research Question, and Hypothesis — 15 points

- **13–15:** Precise problem definition, meaningful research question, concrete example, and testable hypothesis.
- **9–12:** Mostly clear, but some missing detail or weak prediction.
- **5–8:** Vague problem or hypothesis; audience struggles to understand the goal.
- **0–4:** Major required elements missing.

### Algorithm Explanations — 25 points

- **22–25:** All three algorithms are accurately explained in the context of the project, including meaningful technical details and differences.
- **17–21:** All three are covered, with minor gaps or inaccuracies.
- **10–16:** Descriptions are superficial or significant details are missing.
- **0–9:** One or more algorithms are not meaningfully explained.

### Experimental Design — 15 points

- **13–15:** Clear, reproducible, and fair experimental design with appropriate metrics and trial methodology.
- **9–12:** Reasonable testing plan with some missing controls or details.
- **5–8:** Limited explanation of testing or questionable fairness.
- **0–4:** Experimental method is largely missing.

### Results and Visualizations — 20 points

- **18–20:** Accurate, readable graphs and data that clearly compare computational effort and solution quality.
- **14–17:** Relevant results with minor presentation or reporting issues.
- **8–13:** Limited data, unclear graphs, or incomplete comparisons.
- **0–7:** Results are largely absent or uninterpretable.

### Discussion, Conclusions, and Limitations — 15 points

- **13–15:** Thoughtful interpretation, connection to algorithmic principles, clear conclusion, and honest discussion of limitations.
- **9–12:** Sound conclusions with limited interpretation or discussion of limitations.
- **5–8:** Mostly restates results without explaining them.
- **0–4:** Conclusions are missing or unsupported.

### Organization, Delivery, and Team Participation — 10 points

- **9–10:** Clear, professional, accessible presentation; within time; all team members contribute meaningfully.
- **7–8:** Generally effective presentation with minor delivery or organization issues.
- **4–6:** Uneven participation, difficult-to-read slides, or substantial time management issues.
- **0–3:** Presentation is disorganized or significantly incomplete.

**Total: 100 points**

## Final Reminder

**A science fair presentation tells a story: Question → Hypothesis → Method → Evidence → Conclusion.**

Your college-level responsibility is to make that story **reproducible, technically accurate, and supported by data**. Your strongest slide will not necessarily be the one with the most complex code—it will be the one that helps your audience understand an important finding about your algorithms.

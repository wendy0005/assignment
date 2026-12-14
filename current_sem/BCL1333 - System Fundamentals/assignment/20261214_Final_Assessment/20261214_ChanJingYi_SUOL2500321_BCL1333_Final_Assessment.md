# Multithreaded Task Processing System

<div class="cover-subtitle">Implementation, debugging and performance report</div>

<div class="cover-details">
<p><strong>Final Assessment</strong><br>BCL1333 System Fundamentals<br>September to December 2026</p>
<p><strong>Chan Jing Yi</strong><br>Student ID&nbsp; SUOL2500321</p>
</div>

<div class="page-break"></div>

## 1. Introduction

The Multithreaded Task Processing System simulates two workers completing operations in the same Java process. Each operation adds one to a shared counter, so two workers assigned 200,000 operations each should report 400,000 completions. Running an unsynchronized version and a synchronized version with the same workload shows whether the count remains correct when the workers update it concurrently and how synchronization affects elapsed time.

## 2. Program Design and Implementation

`Main` validates the optional operation count and runs the two versions in sequence. Each version creates one fresh `Counter` and two named `Worker` threads that share it. `Counter` stores the total as a `long` so that twice the largest positive `int` input fits. `Worker` extends `Thread` and performs one increment per loop iteration, using the method selected for that version. Each version prints its expected count, observed count and elapsed time after both workers finish.

<figure>
<img src="report_sources/evidence/final-run.png" alt="IntelliJ Run console with a synchronized result of 400000 and an unsynchronized result of 319633">
<figcaption>Figure 1. IntelliJ IDEA run with 200,000 operations per worker. The synchronized counter reached 400,000 and the unsynchronized counter recorded 319,633.</figcaption>
</figure>

## 3. Multithreading Explanation

A thread is a sequence of execution within a process. The two workers execute the same task independently and can overlap while accessing the same counter. Calling `start()` schedules each worker to execute its `run()` method on a separate thread. `Main` starts both workers before it calls `join()` on either one. Each `join()` waits for its worker to terminate, and the Java memory model makes the worker’s actions visible to the main thread after a successful join (Oracle, 2025c, 2025d).

<div class="page-break"></div>

## 4. Error Handling

With no argument, the program uses 200,000 operations per worker. It expects at most one command line argument. `Integer.parseInt()` converts that argument and throws `NumberFormatException` on text, a decimal fraction or a number outside the signed `int` range (Oracle, 2025a). A separate check rejects zero and negative values. Each invalid case prints an error before any worker starts.

<figure class="wide">
<img src="report_sources/evidence/input.png" alt="Java input parsing, the NumberFormatException handler and the check for a positive repetition count">
<figcaption>Figure 2. Input validation in <code>Main.main()</code>.</figcaption>
</figure>

If the main thread is interrupted during a `join()`, Java throws `InterruptedException` and clears the main thread’s interrupt status (Oracle, 2025c). The handler interrupts both workers and restores the main thread’s status. Workers check their interrupt flags in the loop condition and exit when they observe cancellation. The failed trial returns before printing any count or timing, and `Main` skips the second version if the first was cancelled.

<figure class="wide">
<img src="report_sources/evidence/interrupt.png" alt="IntelliJ code showing the join calls and interrupt handling">
<figcaption>Figure 3. Cancellation and interrupt status restoration in <code>Main.runTest()</code>.</figcaption>
</figure>

| Verification input | Observed behaviour |
| --- | --- |
| `abc`, `2.5`, `2147483648` | Positive whole number error |
| `0`, `-2` | Positive operation count error |
| Two arguments | Usage message |
| Interrupted main thread | Cancellation message, restored interrupt status and worker termination |

<div class="page-break"></div>

## 5. Debugging Log

| Item | Description |
| --- | --- |
| Original problem | `Worker.run()` started the loop index at 1 and used the condition `i < repetitions`. This allows only `repetitions − 1` iterations per worker. |
| Expected behaviour | With a program argument of `1`, each worker should increment once. The expected total is 2. |
| Actual behaviour | Both branches in the original program reported 0. The first comparison evaluated `1 < 1`, so neither worker entered the loop. |
| Debugging method | Ran the starter code in IntelliJ IDEA with a breakpoint on the loop in `Worker.run()`. Inspected `repetitions = 1` in Threads & Variables and the starting index in the editor. Resumed execution and checked the console. |
| Correction | Initialised `i` to 0 and kept the strict upper bound. With `n` repetitions, the indices run from 0 through `n − 1` when the worker is uninterrupted. |
| Result after correction | With the same argument, both versions reported 2. The synchronized version also reported the expected 400,000 in all five full workload trials. |

<figure>
<img src="report_sources/evidence/starter-breakpoint.png" alt="IntelliJ breakpoint on the original loop and debugger variables showing repetitions equals 1">
<figcaption>Figure 4. Original loop at the breakpoint and the corresponding Threads &amp; Variables pane.</figcaption>
</figure>

<figure>
<img src="report_sources/evidence/starter-result.png" alt="IntelliJ debugger console showing expected result 2 and actual result 0">
<figcaption>Figure 5. The original program reported zero operations with one operation assigned to each worker.</figcaption>
</figure>

<div class="page-break"></div>

## 6. Synchronization Strategy

The shared data is the `value` field of the single `Counter` used by both workers in a trial. The statement `value++` reads the current value, adds one and writes the result. The unsynchronized accesses can occur concurrently. If both workers read 20 before either writes, both compute 21 and store 21. The final value should be 22, so one update is lost. This is a race condition because the result depends on the relative timing of the threads (Oracle, 2025d).

The `synchronized` modifier makes the increment method acquire the monitor of its `Counter` instance. Since both workers use the same instance, only one can carry out the full increment at a time. The lock covers the shared update while the worker loop and thread management remain outside the method. `getValue()` runs after both joins, when neither worker is changing the counter (Oracle, 2025d).

<figure>
<img src="report_sources/evidence/sync.png" alt="Counter class with naive and synchronized increment methods in IntelliJ">
<figcaption>Figure 6. The instance monitor protects the increment in <code>incrementSynchronized()</code>.</figcaption>
</figure>

A small workload can allow the naive branch to reach the expected total, as the corrected one operation run did. That result depends on the execution order. The larger trials exposed lost updates in the naive branch and produced the same correct total in the synchronized branch.

<div class="page-break"></div>

## 7. Performance Measurement and Results

Five paired runs were performed on an Apple M5 with OpenJDK 25.0.1. A fresh Java process ran both versions for each trial, in the same order, with 200,000 operations per worker and 400,000 expected per version. `System.nanoTime()` was sampled immediately before both `start()` calls and after both `join()` calls. The difference was divided by 1,000,000 to convert nanoseconds to milliseconds. The timed interval includes worker startup, execution and joining. Counter construction and result printing occur outside it (Oracle, 2025b).

| Trial | Without sync (ms) | Count | With sync (ms) | Count |
| --- | ---: | ---: | ---: | ---: |
| 1 | 8.367167 | 352,338 | 12.059958 | 400,000 |
| 2 | 13.718708 | 255,682 | 29.697084 | 400,000 |
| 3 | 12.882584 | 266,946 | 53.239250 | 400,000 |
| 4 | 9.654584 | 303,567 | 26.463000 | 400,000 |
| 5 | 14.479375 | 256,304 | 32.753875 | 400,000 |
| Mean time | **11.820484** |  | **30.842633** |  |

The mean was calculated as 59.102418 ÷ 5 = 11.820484 ms without synchronization and 154.213167 ÷ 5 = 30.842633 ms with synchronization, after rounding to six decimal places.

The synchronized branch averaged about 2.61 times the elapsed time of the naive branch and produced the correct count in all five trials. The naive branch lost between 47,662 and 144,318 updates. Acquiring and releasing the monitor for each update and waiting for the monitor when contended can add time. The trials also include thread scheduling and JVM warmup effects within the measured work, such as runtime compilation. Since the naive branch always ran first and there were five trials, the observed ratio describes this experiment.

## 8. Conclusion

The boundary test exposed the loop defect, and the corrected loop handled an assignment of one operation per worker. Input validation rejected malformed and nonpositive values, and interruption cancelled an incomplete trial. At the full workload, protecting the counter with an instance monitor preserved all 400,000 operations on every run. For this shared counter, the additional elapsed time accompanied a consistent, correct result.

<div class="page-break"></div>

## 9. References

<p class="ref">Oracle. (2025a). <em>Integer (Java SE 25 &amp; JDK 25).</em> <a href="https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Integer.html">https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Integer.html</a></p>

<p class="ref">Oracle. (2025b). <em>System (Java SE 25 &amp; JDK 25).</em> <a href="https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/System.html">https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/System.html</a></p>

<p class="ref">Oracle. (2025c). <em>Thread (Java SE 25 &amp; JDK 25).</em> <a href="https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html">https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html</a></p>

<p class="ref">Oracle. (2025d). <em>The Java language specification, Java SE 25 edition. Chapter 17, Threads and locks.</em> <a href="https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html">https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html</a></p>

# Operating Systems Individual Assignment

**BCL1213 Operating Systems**  
**Chan Jing Yi · SUOL2500321**  
**September to December 2026**

<!-- The PDF begins with the issued cover page. Each Gantt source entry gives the service number and run duration in seconds, in dispatch order. -->

## Table of contents

| Section | PDF page |
|---|---:|
| Introduction | 2 |
| Part A · Scheduling a container hosting node | 3 |
| A1. Scheduling calculations | 3 |
| A2. Recommendations | 5 |
| Part B · Deadlock in a distributed microservices system | 7 |
| B1. Snapshot and safety analysis | 7 |
| B2. Resource requests and deadlock response | 8 |
| Part C · Critical analysis | 10 |
| C1. Selecting a scheduling policy beyond the mean | 10 |
| C2. Deadlock strategy under changing demand | 10 |
| Self-reflection | 11 |
| Conclusion | 11 |
| References | 12 |
| Appendix A · Round Robin ready queue traces | 12 |
| Appendix B · Input data and arithmetic | 14 |

# Introduction

A deployment scheduler can favour jobs that finish quickly, protect customer facing services, or give every ready job a regular opportunity to run. These objectives can lead to different choices even when the workload finishes at the same time. This report compares waiting, turnaround and first response across four policies on a single container hosting node using the same six arrivals and CPU bursts.

The second case examines five microservices sharing connections, locks and consumers. The analysis first tests for a feasible completion sequence at the declared maxima, then considers two proposed grants and a separate incident involving circular wait. The scheduling results describe an exact trace, while the resource analysis describes what the coordinator can guarantee under its assumptions.

# Part A · Scheduling a container hosting node

## A1. Scheduling calculations

Let A be arrival, B be CPU burst, F be first dispatch and C be completion. Turnaround is T = C − A. The model contains only CPU execution and ready queue waiting, so total waiting is W = T − B. First response R = F − A measures time until first CPU service (Arpaci-Dusseau & Arpaci-Dusseau, 2023). With a single uninterrupted burst, W equals R. Appendix B shows the substitutions for every service. All times use seconds and context switches add zero time. The bursts sum to 42 seconds, and every schedule finishes at time 42 because ready work is always present.

Appendix B lists the inputs as well as the full calculations.

### A1(a) First Come, First Served

FCFS runs services in log order. The other five jobs arrive while S1 runs, so the queue at time 10 is S2, S3, S4, S5 and S6. Adding each burst to the preceding completion gives the finish times below. S6 illustrates the effect of the queue because it waits 31 seconds for a two second burst, partly due to the 12 second S3 batch job.

~~~gantt
1:10 2:3 3:12 4:6 5:9 6:2
~~~

| Service | C | T | W |
| --- | ---: | ---: | ---: |
| S1 | 10 | 10 | 0 |
| S2 | 13 | 12 | 9 |
| S3 | 25 | 23 | 11 |
| S4 | 31 | 27 | 21 |
| S5 | 40 | 32 | 23 |
| S6 | 42 | 33 | 31 |

Mean W = (0 + 9 + 11 + 21 + 23 + 31) ÷ 6 = **15.83 s**. Mean T = (10 + 12 + 23 + 27 + 32 + 33) ÷ 6 = **22.83 s**.

### A1(b) Non-preemptive Shortest Job First

Only S1 is available at time 0, so it runs for ten seconds. At time 10, the shortest ready burst is S6 at two seconds. Taking the shortest remaining ready job at each completion gives S2 at 12, S4 at 15, S5 at 21 and S3 at 30. S3 arrives at time 2 and waits until time 30.

~~~gantt
1:10 6:2 2:3 4:6 5:9 3:12
~~~

| Service | C | T | W |
| --- | ---: | ---: | ---: |
| S1 | 10 | 10 | 0 |
| S2 | 15 | 14 | 11 |
| S3 | 42 | 40 | 28 |
| S4 | 21 | 17 | 11 |
| S5 | 30 | 22 | 13 |
| S6 | 12 | 3 | 1 |

Mean W = (0 + 11 + 28 + 11 + 13 + 1) ÷ 6 = **10.67 s**. Mean T = (10 + 14 + 40 + 17 + 22 + 3) ÷ 6 = **17.67 s**.

### A1(c) Round Robin with a four second quantum

The head of the queue runs for the lesser of the quantum and the remaining burst. New arrivals join the tail, and an unfinished job returns to the tail after its slice. At an exact boundary, admit new arrivals before reinserting the expired job. Thus at time 4 the queue is S2, S3, S4, S1. S2 finishes in three seconds. S5 and S6 arrive during S3’s slice, so at time 11 the queue is S4, S1, S5, S6, S3. Appendix A records all dispatch decisions for both quantum lengths.

S1 waits from 4 to 15 and from 19 to 31, giving 11 + 12 = 23 seconds. S5 waits from 8 to 19, 23 to 33 and 37 to 41, giving 11 + 10 + 4 = 25 seconds. These values agree with T − B and include every wait between slices.

~~~gantt
1:4 2:3 3:4 4:4 1:4 5:4 6:2 3:4 4:2 1:2 5:4 3:4 5:1
~~~

| Service | C | T | W | R |
| --- | ---: | ---: | ---: | ---: |
| S1 | 33 | 33 | 23 | 0 |
| S2 | 7 | 6 | 3 | 3 |
| S3 | 41 | 39 | 27 | 5 |
| S4 | 31 | 27 | 21 | 7 |
| S5 | 42 | 34 | 25 | 11 |
| S6 | 25 | 16 | 14 | 14 |

Mean W = (23 + 3 + 27 + 21 + 25 + 14) ÷ 6 = **18.83 s**. Mean T = (33 + 6 + 39 + 27 + 34 + 16) ÷ 6 = **25.83 s**. Mean R = (0 + 3 + 5 + 7 + 11 + 14) ÷ 6 = **6.67 s**.

### A1(d) Non-preemptive priority scheduling

At time 10 interactive jobs take precedence. By arrival order, S2 starts at 10, S4 at 13 and S6 at 19. S3 arrived before S5, so they start at 21 and 33 respectively. Moving S3 behind the interactive jobs advances S4’s start by 12 seconds relative to FCFS.

~~~gantt
1:10 2:3 4:6 6:2 3:12 5:9
~~~

| Service | C | T | W |
| --- | ---: | ---: | ---: |
| S1 | 10 | 10 | 0 |
| S2 | 13 | 12 | 9 |
| S3 | 33 | 31 | 19 |
| S4 | 19 | 15 | 9 |
| S5 | 42 | 34 | 25 |
| S6 | 21 | 12 | 10 |

Mean W = (0 + 9 + 19 + 9 + 25 + 10) ÷ 6 = **12.00 s**. Mean T = (10 + 12 + 31 + 15 + 34 + 12) ÷ 6 = **19.00 s**.

### A1(e) Aging an overdue ETL job

The scheduler could dispatch interactive work first until an overdue batch job has waited 12 seconds. Once eligible, the longest waiting promoted job receives the next dispatch after the running job completes. The threshold is illustrative. It should reflect the ETL deadline and the longest uninterrupted burst. Other batch jobs could age at a longer threshold.

S5 has waited 11 seconds when S6 is chosen at time 19. It crosses the threshold at 20 and can run from 21 to 30 ahead of S3. That reduces its wait from 25 to 13 seconds and preserves all four interactive completion times on this trace. S3 finishes nine seconds later. Under heavier arrivals, a promoted batch job can delay interactive work. Long preceding bursts can also prevent a threshold from guaranteeing a deadline.

## A2. Recommendations

### A2(a) Comparison of the four policies

| Policy | Mean W (s) | Mean T (s) | Mean R (s) | S5 W (s) | S5 C (s) |
|---|---:|---:|---:|---:|---:|
| FCFS | 15.83 | 22.83 | 15.83 | 23 | 40 |
| SJF | 10.67 | 17.67 | 10.67 | 13 | 30 |
| Round Robin, q = 4 s | 18.83 | 25.83 | 6.67 | 25 | 42 |
| Priority | 12.00 | 19.00 | 12.00 | 25 | 42 |

SJF leads on both averages, which rank the policies identically because T − W equals the fixed mean burst of seven seconds. It removes 31 seconds of combined waiting relative to FCFS. It completes S5 at time 30, ten seconds ahead of FCFS and twelve ahead of both Round Robin with q = 4 and strict priority.

The worst interactive first response is 10 seconds under priority versus 11 under SJF. Priority finishes S4 two seconds earlier, though both policies finish all interactive jobs by 21. Round Robin at q = 4 gives Redis its fastest finish, at time 7, but moves nginx completion from 10 to 33. Web tier readiness can therefore outweigh an improvement in mean first response.

### A2(b) Round Robin with a two second quantum

At time 2, S3 arrives behind S2 and ahead of the expired S1. At time 4, S4 arrives before S2 is reinserted with one second left. The queue is S3, S1, S4, S2. S5 similarly precedes the expired S1 at 8, and S6 joins during the next slice.

~~~gantt
1:2 2:2 3:2 1:2 4:2 2:1 3:2 5:2 1:2 6:2 4:2 3:2 5:2 1:2 4:2 3:2 5:2 1:2 3:2 5:2 3:2 5:1
~~~

| Service | C | T | W | R |
| --- | ---: | ---: | ---: | ---: |
| S1 | 35 | 35 | 25 | 0 |
| S2 | 11 | 10 | 7 | 1 |
| S3 | 41 | 39 | 27 | 2 |
| S4 | 29 | 25 | 19 | 4 |
| S5 | 42 | 34 | 25 | 5 |
| S6 | 19 | 10 | 8 | 8 |

Mean W = (25 + 7 + 27 + 19 + 25 + 8) ÷ 6 = **18.50 s**. Mean T = (35 + 10 + 39 + 25 + 34 + 10) ÷ 6 = **25.50 s**. Mean R = (0 + 1 + 2 + 4 + 5 + 8) ÷ 6 = **3.33 s**.

The smaller quantum reduces total waiting by two seconds, improving both means by 2 ÷ 6 = 0.33 seconds. It halves total first response from 40 to 20 seconds. S6’s first response improves from 14 to 8 seconds. S2 starts two seconds sooner but finishes four seconds later because its burst spans two turns. S5 starts six seconds earlier, yet still finishes at time 42.

The shorter slice produces 22 run intervals and 21 handoffs, compared with 13 intervals and 12 handoffs for q = 4. Both schedules consume 42 seconds at zero overhead. On an actual node, more frequent switches can consume CPU time and disrupt cache locality (Arpaci-Dusseau & Arpaci-Dusseau, 2023). The choice depends on the value of faster first dispatch and the cost of those handoffs.

### A2(c) Memo to the operations team

**To** Operations Team  
**From** Deployment Scheduling Analyst  
**Subject** Scheduling the Monday deployment window

Use non-preemptive SJF for this window. It has a mean waiting time of 10.67 seconds and a mean turnaround of 17.67 seconds. The monitoring agent waits one second, nginx completes at time 10, and all interactive services finish by time 21. Check whether Redis and the inference API can each wait 11 seconds. Strict priority can start both two seconds sooner.

S5 finishes at time 30 after waiting 13 seconds, its earliest completion among the assessed schedules. More short jobs could delay it in later windows. Monitor the oldest ready job, including S3, and flag S5 when its projected finish threatens the recovery deadline. Validate the burst estimates against deployment records before adopting SJF for larger queues.

# Part B · Deadlock in a distributed microservices system

## B1. Snapshot and safety analysis

### B1(a) Need and Available

All vectors follow the order (D, F, M), for database connections, file locks and message queue consumers. Need equals Maximum minus Allocation. Appendix B shows the subtractions.

| Service | Allocation | Maximum | Need |
|---|---|---|---|
| P1 Auth | (0, 1, 0) | (7, 5, 3) | (7, 4, 3) |
| P2 Inventory | (2, 0, 0) | (3, 2, 2) | (1, 2, 2) |
| P3 Checkout | (3, 0, 2) | (9, 0, 2) | (6, 0, 0) |
| P4 Payment | (2, 1, 1) | (2, 2, 2) | (0, 1, 1) |
| P5 Notification | (0, 0, 2) | (4, 3, 3) | (4, 3, 1) |

Allocated totals are (0 + 2 + 3 + 2 + 0, 1 + 0 + 0 + 1 + 0, 0 + 0 + 2 + 1 + 2) = (7, 2, 5). The available vector is (10, 5, 7) − (7, 2, 5) = **(3, 3, 2)**.

### B1(b) Safety of the original snapshot

The safety test begins with Work equal to Available and Finish false for every service. A service can finish if its Need fits Work component by component. Its simulated completion adds its original Allocation to Work. Resources temporarily supplied to meet Need are returned and cancel in the update (Dijkstra, 1982).

P2 and P4 can finish initially. P2 uses two free consumers and returns two additional database slots. P3 still lacks one database slot. Completing P4 makes P1 eligible. Finish lists the services marked true. All others remain false.

| Completed | Need used | Work before | Work after | Finish after |
|---|---|---|---|---|
| None | | (3, 3, 2) | (3, 3, 2) | None |
| P2 | (1, 2, 2) | (3, 3, 2) | (5, 3, 2) | P2 |
| P4 | (0, 1, 1) | (5, 3, 2) | (7, 4, 3) | P2, P4 |
| P1 | (7, 4, 3) | (7, 4, 3) | (7, 5, 3) | P1, P2, P4 |
| P3 | (6, 0, 0) | (7, 5, 3) | (10, 5, 5) | P1, P2, P3, P4 |
| P5 | (4, 3, 1) | (10, 5, 5) | (10, 5, 7) | P1, P2, P3, P4, P5 |

The original state is **safe**. A complete sequence is **P2 → P4 → P1 → P3 → P5**. Work ends at total capacity, confirming that all original allocations were returned.

### B1(c) Revised maximum for Checkout

Under the revised maximum, P3’s Need is (7, 0, 2) − (3, 0, 2) = **(4, 0, 0)**. Allocation and Available stay unchanged. After P2 finishes, Work is (5, 3, 2), which covers the revised P3 claim. Its original need of six database slots would have prevented that choice.

| Completed | Need used | Work before | Work after | Finish after |
|---|---|---|---|---|
| None | | (3, 3, 2) | (3, 3, 2) | None |
| P2 | (1, 2, 2) | (3, 3, 2) | (5, 3, 2) | P2 |
| P3 | (4, 0, 0) | (5, 3, 2) | (8, 3, 4) | P2, P3 |
| P4 | (0, 1, 1) | (8, 3, 4) | (10, 4, 5) | P2, P3, P4 |
| P1 | (7, 4, 3) | (10, 4, 5) | (10, 5, 5) | P1, P2, P3, P4 |
| P5 | (4, 3, 1) | (10, 5, 5) | (10, 5, 7) | P1, P2, P3, P4, P5 |

The state remains **safe**. An additional sequence is **P2 → P3 → P4 → P1 → P5**. Overstating a maximum can defer work that could finish and release resources. Understating it risks a later request above the declared claim, which the coordinator must deny or handle outside the safety guarantee. The revision should reflect a verified limit on simultaneous Checkout demand.

## B2. Resource requests and deadlock response

### B2(a) P1 requests (1, 0, 2)

Against P1’s original Need, (1, 0, 2) ≤ (7, 4, 3) component by component. Against original Available, (1, 0, 2) ≤ (3, 3, 2), so both preliminary checks pass. The tentative allocation adds the request to P1’s existing holdings, giving (0, 1, 0) + (1, 0, 2) = (1, 1, 2). Its revised Need is (7, 4, 3) − (1, 0, 2) = (6, 4, 1). Available becomes (3, 3, 2) − (1, 0, 2) = (2, 3, 0). The other rows continue to use their original values.

| Service | Tentative Allocation | Tentative Need | Components blocking completion |
|---|---|---|---|
| P1 | (1, 1, 2) | (6, 4, 1) | D, F and M |
| P2 | (2, 0, 0) | (1, 2, 2) | M |
| P3 | (3, 0, 2) | (6, 0, 0) | D |
| P4 | (2, 1, 1) | (0, 1, 1) | M |
| P5 | (0, 0, 2) | (4, 3, 1) | D and M |

Finish stays at (F, F, F, F, F), with Work fixed at (2, 3, 0). No service can finish first, so the grant is **unsafe**. Defer the request, retain the original snapshot and reconsider it after releases. The grant would consume all free consumers and leave too few database slots for P3, the only service requiring no more consumers. An actual deadlock depends on the services’ current waits.

### B2(b) P4 requests (3, 3, 0)

Starting from the original P4 Need of (0, 1, 1), D and F exceed the claim because 3 > 0 and 3 > 1. M satisfies 0 ≤ 1. The availability check passes because (3, 3, 0) ≤ (3, 3, 2). **Reject the request** at the claim check. No tentative Allocation or Work update follows. A genuine increase in demand requires a separate review and a fresh safety assessment.

### B2(c) Wait-for graph and recovery

~~~mermaid
flowchart LR
    P4["P4 · Payment"] -->|"File lock held by P1"| P1["P1 · Auth"]
    P1 -->|"Consumer held by P4"| P4
~~~

Each edge points from a waiter to the holder it needs. Neither transaction can release its resource while waiting, so P4 → P1 → P4 is a deadlock under the stated dependencies. With interchangeable pooled units, establish the dependency only if another unit cannot satisfy the request. Distributed detection also needs to account for delays in observing dependencies (Chandy et al., 1983).

One recovery action is to abort the affected Auth transaction and roll it back, releasing its file lock through the coordinator. Payment can then obtain the lock, continue, and release the consumer. Auth can retry with the same operation identifier after backoff. This sacrifices in flight authentication work, and login latency can rise during the flash sale. The victim should be chosen using the rollback cost and the impact on users so that the same service is not repeatedly interrupted.

A second action is to pause the affected Payment consumer at a confirmed checkpoint and return its lease. Auth can acquire the released consumer, complete its work and free the file lock, after which Payment resumes. This is viable only if the consumer can be released independently of committing the blocked payment operation and any stale lease holder is prevented from continuing. The operational cost is temporary interruption of payment processing and possible redelivery. A durable checkpoint and a stable idempotency key are needed to avoid repeating a payment side effect during recovery (Featonby, n.d.).

# Part C · Critical analysis

## C1. Selecting a scheduling policy beyond the mean

The minimum observed mean is a useful measure of total waiting, but it can conceal a delay borne by a service with a tight operational target. SJF gives S5 its best result in the assessed trace, and a 13 second wait still consumes time from an already overdue recovery window. If another window has a larger backlog of short deployments, the ETL job may be postponed repeatedly. A deadline miss should be treated as an explicit cost because delayed data can extend the time that operational reports remain stale. The team should compare its projected completion against the latest acceptable data refresh time. For example, if completion were required at time 28, S5 would miss the target even under SJF. This would justify aging or reserving a dispatch opportunity for the ETL job even if aggregate waiting increased. The same review should consider S3, which waits 28 seconds under SJF and could delay readiness of anything that depends on the database.

The second consideration is the distribution of interactive delays. A single mean gives Redis, the monitoring agent and the ETL job equal weight. The reported first response for interactive jobs under SJF ranges from 0 to 11 seconds. A two second Round Robin quantum reduces the largest interactive first response to eight seconds, but moves nginx completion from time 10 to 35. If the target is a maximum time to first CPU service, a shorter quantum or a class aware scheduling rule may be preferable. If user traffic can reach the web tier only after deployment completes, nginx’s completion is more relevant. Under repeated busy windows, per service completion targets, maximum ready queue age and a high percentile of interactive response provide a more meaningful check than estimating tail behaviour from six observations.

SJF relies on burst estimates. An underestimated long job can occupy the node while urgent jobs accumulate. Replaying dense arrival traces with realistic estimate errors would show how often that happens. The strength of SJF on this trace justifies an initial trial against concrete deployment targets.

## C2. Deadlock strategy under changing demand

The Banker’s Algorithm can protect a centrally managed pool when services make enforceable maximum claims and release their allocations at completion. The coordinator evaluates every relevant grant against a consistent allocation state. For n services and m resource types, a straightforward safety check can scan up to n candidates in each of up to n selection rounds, comparing m components for each candidate. The worst case is O(n²m) comparisons per trial. Central coordination is practical for the five services in the snapshot. The costs rise when many short requests contend for the same coordinator and conservative maximums cause deferral. If service replicas, workloads or dependencies change frequently, keeping those declarations accurate is itself a runtime and operational cost.

Deadlock prevention by resource ordering requires every workflow that holds resources while requesting others to obey the same increasing order, including a fixed order for competing instances within a resource class where necessary. For example, acquiring file locks before consumers would prevent Payment from holding a consumer while it requests the required lock. If the order is enforced throughout the relevant call chains and resources are never acquired backwards, there can be no circular wait among those acquisitions. Checks can be simple, but imposing the order may lengthen lock holding times or require workflows to release and reacquire resources. That can reduce concurrency during the flash sale.

For services with variable demands and dependencies that cannot reliably be put into one order, use detection and controlled recovery as the primary strategy. The coordinator can record current holders and waiters and inspect sustained waits for a cycle. Its analysis should reflect one consistent view of dependencies or revalidate the cycle before taking action, since services may have moved on by the time observations arrive (Chandy et al., 1983). This avoids requiring maximum claims for every service. Detection and rollback still consume resources, and an actual deadlock can interrupt customer requests until a victim is recovered. Restrict rollback to the affected unit of work, use replay protection for operations with external effects, and monitor both time to resolve a cycle and the number of requests interrupted. Keep ordering for resource paths that can enforce it cheaply. The combination accepts delays from occasional recovery in exchange for accommodating fluctuating demand without systematic deferral based on unreliable claims.

# Self-reflection

S5 receives CPU six seconds earlier with a two second Round Robin quantum than with a four second quantum, but finishes at the same time. Using only first dispatch would miss that result. The treatment of arrivals at a slice boundary also changes the queue, so recording that convention makes the timing reproducible.

P1’s request shows why availability and safety are separate checks. Supplying its request leaves no feasible first completion. Listing the blocking resource for each service makes the result easier to verify. A follow up study could vary the arrival patterns, burst estimates and claims to test how well the recommendations carry to other workloads.

# Conclusion

For the specified deployments, non-preemptive SJF delivers the lowest mean waiting and turnaround and the earliest completion for S5. A shorter Round Robin quantum improves first response but leaves S5’s completion unchanged. Individual service readiness targets and the ETL deadline should guide the operations decision.

Both the original snapshot and the revised Checkout claim are safe. P1’s request must wait because it would prevent a feasible first completion. P4’s request exceeds its declared claim. For changing demands, detection and controlled recovery accommodate variable claims, with transaction rollback or a consumer handoff available to break an observed cycle.

# References

Arpaci-Dusseau, R. H., & Arpaci-Dusseau, A. C. (2023). *Operating systems: Three easy pieces* (Version 1.10). Arpaci-Dusseau Books. [https://pages.cs.wisc.edu/~remzi/OSTEP/](https://pages.cs.wisc.edu/~remzi/OSTEP/)

Chandy, K. M., Misra, J., & Haas, L. M. (1983). Distributed deadlock detection. *ACM Transactions on Computer Systems, 1*(2), 144–156. [https://www.cs.utexas.edu/~misra/scannedPdf.dir/DistrDeadlockDetection.pdf](https://www.cs.utexas.edu/~misra/scannedPdf.dir/DistrDeadlockDetection.pdf)

Dijkstra, E. W. (1982). The mathematics behind the Banker’s Algorithm. In *Selected writings on computing: A personal perspective* (pp. 308–312). Springer. [https://www.cs.utexas.edu/~EWD/transcriptions/EWD06xx/EWD623.html](https://www.cs.utexas.edu/~EWD/transcriptions/EWD06xx/EWD623.html)

Featonby, M. (n.d.). *Making retries safe with idempotent APIs*. Amazon Web Services. [https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

# Appendix A · Round Robin ready queue traces

The ready queue is shown immediately before dispatch, after admitting arrivals through that time and reinserting the previous job if it still has work. The first entry is dispatched. The remaining burst column shows that job’s remaining CPU work at the end of its interval.

## Quantum of 4 seconds

| Dispatch (s) | Ready queue before dispatch | Runs until (s) | Remaining burst (s) |
|---:|---|---:|---:|
| 0 | **S1** | 4 | 6 |
| 4 | **S2**, S3, S4, S1 | 7 | 0 |
| 7 | **S3**, S4, S1 | 11 | 8 |
| 11 | **S4**, S1, S5, S6, S3 | 15 | 2 |
| 15 | **S1**, S5, S6, S3, S4 | 19 | 2 |
| 19 | **S5**, S6, S3, S4, S1 | 23 | 5 |
| 23 | **S6**, S3, S4, S1, S5 | 25 | 0 |
| 25 | **S3**, S4, S1, S5 | 29 | 4 |
| 29 | **S4**, S1, S5, S3 | 31 | 0 |
| 31 | **S1**, S5, S3 | 33 | 0 |
| 33 | **S5**, S3 | 37 | 1 |
| 37 | **S3**, S5 | 41 | 0 |
| 41 | **S5** | 42 | 0 |

## Quantum of 2 seconds

| Dispatch (s) | Ready queue before dispatch | Runs until (s) | Remaining burst (s) |
|---:|---|---:|---:|
| 0 | **S1** | 2 | 8 |
| 2 | **S2**, S3, S1 | 4 | 1 |
| 4 | **S3**, S1, S4, S2 | 6 | 10 |
| 6 | **S1**, S4, S2, S3 | 8 | 6 |
| 8 | **S4**, S2, S3, S5, S1 | 10 | 4 |
| 10 | **S2**, S3, S5, S1, S6, S4 | 11 | 0 |
| 11 | **S3**, S5, S1, S6, S4 | 13 | 8 |
| 13 | **S5**, S1, S6, S4, S3 | 15 | 7 |
| 15 | **S1**, S6, S4, S3, S5 | 17 | 4 |
| 17 | **S6**, S4, S3, S5, S1 | 19 | 0 |
| 19 | **S4**, S3, S5, S1 | 21 | 2 |
| 21 | **S3**, S5, S1, S4 | 23 | 6 |
| 23 | **S5**, S1, S4, S3 | 25 | 5 |
| 25 | **S1**, S4, S3, S5 | 27 | 2 |
| 27 | **S4**, S3, S5, S1 | 29 | 0 |
| 29 | **S3**, S5, S1 | 31 | 4 |
| 31 | **S5**, S1, S3 | 33 | 3 |
| 33 | **S1**, S3, S5 | 35 | 0 |
| 35 | **S3**, S5 | 37 | 2 |
| 37 | **S5**, S3 | 39 | 1 |
| 39 | **S3**, S5 | 41 | 0 |
| 41 | **S5** | 42 | 0 |

# Appendix B · Input data and arithmetic

## Table B1. Deployment workload

| Service | Deployment | A | B | Class |
|---|---|---:|---:|---|
| S1 | nginx web tier | 0 | 10 | Interactive |
| S2 | Redis cache | 1 | 3 | Interactive |
| S3 | PostgreSQL init | 2 | 12 | Batch |
| S4 | ML inference API | 4 | 6 | Interactive |
| S5 | Nightly ETL rerun | 8 | 9 | Batch |
| S6 | Monitoring agent | 9 | 2 | Interactive |

## FCFS

| Service | C | T = C − A | W = T − B |
|---|---:|---:|---:|
| S1 | 10 | 10 − 0 = 10 | 10 − 10 = 0 |
| S2 | 13 | 13 − 1 = 12 | 12 − 3 = 9 |
| S3 | 25 | 25 − 2 = 23 | 23 − 12 = 11 |
| S4 | 31 | 31 − 4 = 27 | 27 − 6 = 21 |
| S5 | 40 | 40 − 8 = 32 | 32 − 9 = 23 |
| S6 | 42 | 42 − 9 = 33 | 33 − 2 = 31 |

## Shortest Job First

| Service | C | T = C − A | W = T − B |
|---|---:|---:|---:|
| S1 | 10 | 10 − 0 = 10 | 10 − 10 = 0 |
| S2 | 15 | 15 − 1 = 14 | 14 − 3 = 11 |
| S3 | 42 | 42 − 2 = 40 | 40 − 12 = 28 |
| S4 | 21 | 21 − 4 = 17 | 17 − 6 = 11 |
| S5 | 30 | 30 − 8 = 22 | 22 − 9 = 13 |
| S6 | 12 | 12 − 9 = 3 | 3 − 2 = 1 |

## Round Robin, q = 4 seconds

| Service | F | C | T = C − A | W = T − B | R = F − A |
|---|---:|---:|---:|---:|---:|
| S1 | 0 | 33 | 33 − 0 = 33 | 33 − 10 = 23 | 0 − 0 = 0 |
| S2 | 4 | 7 | 7 − 1 = 6 | 6 − 3 = 3 | 4 − 1 = 3 |
| S3 | 7 | 41 | 41 − 2 = 39 | 39 − 12 = 27 | 7 − 2 = 5 |
| S4 | 11 | 31 | 31 − 4 = 27 | 27 − 6 = 21 | 11 − 4 = 7 |
| S5 | 19 | 42 | 42 − 8 = 34 | 34 − 9 = 25 | 19 − 8 = 11 |
| S6 | 23 | 25 | 25 − 9 = 16 | 16 − 2 = 14 | 23 − 9 = 14 |

## Priority

| Service | C | T = C − A | W = T − B |
|---|---:|---:|---:|
| S1 | 10 | 10 − 0 = 10 | 10 − 10 = 0 |
| S2 | 13 | 13 − 1 = 12 | 12 − 3 = 9 |
| S3 | 33 | 33 − 2 = 31 | 31 − 12 = 19 |
| S4 | 19 | 19 − 4 = 15 | 15 − 6 = 9 |
| S5 | 42 | 42 − 8 = 34 | 34 − 9 = 25 |
| S6 | 21 | 21 − 9 = 12 | 12 − 2 = 10 |

## Round Robin, q = 2 seconds

| Service | F | C | T = C − A | W = T − B | R = F − A |
|---|---:|---:|---:|---:|---:|
| S1 | 0 | 35 | 35 − 0 = 35 | 35 − 10 = 25 | 0 − 0 = 0 |
| S2 | 2 | 11 | 11 − 1 = 10 | 10 − 3 = 7 | 2 − 1 = 1 |
| S3 | 4 | 41 | 41 − 2 = 39 | 39 − 12 = 27 | 4 − 2 = 2 |
| S4 | 8 | 29 | 29 − 4 = 25 | 25 − 6 = 19 | 8 − 4 = 4 |
| S5 | 13 | 42 | 42 − 8 = 34 | 34 − 9 = 25 | 13 − 8 = 5 |
| S6 | 17 | 19 | 19 − 9 = 10 | 10 − 2 = 8 | 17 − 9 = 8 |

## Need matrix subtractions

| Service | Allocation | Maximum | Need calculation |
|---|---|---|---|
| P1 Auth | (0, 1, 0) | (7, 5, 3) | (7 − 0, 5 − 1, 3 − 0) = (7, 4, 3) |
| P2 Inventory | (2, 0, 0) | (3, 2, 2) | (3 − 2, 2 − 0, 2 − 0) = (1, 2, 2) |
| P3 Checkout | (3, 0, 2) | (9, 0, 2) | (9 − 3, 0 − 0, 2 − 2) = (6, 0, 0) |
| P4 Payment | (2, 1, 1) | (2, 2, 2) | (2 − 2, 2 − 1, 2 − 1) = (0, 1, 1) |
| P5 Notification | (0, 0, 2) | (4, 3, 3) | (4 − 0, 3 − 0, 3 − 2) = (4, 3, 1) |

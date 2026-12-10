# BCL1313 Algorithms and Complexity: Final Assessment

**Student Name:** Chan Jing Yi  
**Student ID:** SUOL2500321  
**Course:** BCL1313 / BCC1313 Algorithms and Complexity  
**Assessment:** Final Assessment (40%) Customer Service Queue Simulation  
**Submission Date:** 10 December 2026  

---

## 1. Technical Documentation

### 1.1 Introduction

Outpatient clinics operate under unpredictable arrival patterns where patient safety and perceived fairness depend heavily on orderly waiting list management. When reception desks rely on informal verbal queues or paper sign in sheets, receptionists struggle to track arrival sequences accurately, especially when vulnerable patients require expedited consultation. Implementing a structured clinic waiting list simulation addresses this operational bottleneck by enforcing strict first in, first out (FIFO) service ordering while elevating high risk groups ahead of routine appointments.

This project models an outpatient clinic waiting list as a menu driven C++17 console application built around a custom Queue Abstract Data Type (ADT). The primary objective is to register incoming patients with validated demographic and service metadata, route each patient into either a priority tier or a standard tier, serve waiting patients in deterministic order, and display real time waiting room status at any point during the session. Rather than relying on standard library container wrappers, the system implements its own singly linked list queue from first principles so that pointer transitions, memory ownership, and asymptotic efficiency remain transparent and verifiable.

### 1.2 System Design

Architectural separation keeps the clinic simulation maintainable and free from global mutable state. The program is organized into four cohesive components: a `Customer` data record, a `CustomerQueue` linked list ADT, a `ClinicQueueManager` triage coordinator, and a `ClinicConsoleApp` user interface layer. Every variable belongs to a clearly scoped structure or class, eliminating global state and allowing the core queue logic to be tested independently of terminal input streams.

Patient records are captured inside the `Customer` struct, which stores a formatted ticket identifier (`P001` for priority patients and `N001` for standard patients), full patient name, validated integer age between 0 and 120, normalized gender (`Male`, `Female`, or `Other`), a boolean pregnancy indicator, a selected clinic service category (`General Consultation`, `Specialist Referral`, `Pharmacy & Lab`, or `Vaccination & Checkup`), a boolean priority flag, and a descriptive priority reason. Separating input capture from queue insertion guarantees that malformed records never enter the waiting list. The console layer reads every user entry as a complete line through `std::getline`, trims leading and trailing whitespace, and validates numeric ranges through `std::istringstream` before passing clean parameters to `ClinicQueueManager`.

```mermaid
flowchart TD
    Start(["Start System"]) --> Menu["Main Menu & Counters"]
    Menu --> Choice{"Menu Choice"}
    Choice -->|"1: Add"| Collect["Validate Patient Details"]
    Collect --> Triage{"Age >= 60 or Pregnant?"}
    Triage -->|Yes| EnqP["Enqueue Priority (Pxxx)"] --> Menu
    Triage -->|No| EnqN["Enqueue Normal (Nxxx)"] --> Menu
    Choice -->|"2: Serve"| HasP{"Priority Empty?"}
    HasP -->|No| DeqP["Serve Priority Front"] --> Menu
    HasP -->|Yes| HasN{"Normal Empty?"}
    HasN -->|No| DeqN["Serve Normal Front"] --> Menu
    HasN -->|Yes| Empty["Show Empty Notice"] --> Menu
    Choice -->|"3: Display"| Show["Show Both Queues"] --> Menu
    Choice -->|"4: Exit"| End(["Print Summary & Exit"])
```

*Figure 1. High level control flow of the clinic waiting list simulation showing menu dispatch, priority triage, and dequeue sequencing.*

### 1.3 Queue Implementation

A queue enforces linear insertion at the rear and removal at the front, preserving chronological arrival order (Cormen et al., 2022). In `CustomerQueue`, each waiting patient occupies a dynamically allocated `Node` containing a `Customer` payload and a `next` pointer to the subsequent node. Maintaining two private pointers, `frontNode` and `rearNode`, alongside an integer `count` allows every core ADT operation to execute in constant time without traversing the list (Weiss, 2014).

During `enqueue`, a new `Node` is allocated on the heap. When the queue is empty, both `frontNode` and `rearNode` point directly to the new node; when nodes already exist, `rearNode->next` links to the new node and `rearNode` advances to it. During `dequeue`, the function first checks `isEmpty()` to prevent underflow. If a node exists, its `Customer` payload is copied to the output parameter, `frontNode` advances to `frontNode->next`, and `rearNode` is explicitly reset to `nullptr` whenever `frontNode` becomes `nullptr` after removing the final element. The detached node is then freed via `delete`, and `count` is decremented.

```mermaid
flowchart LR
    Front(["frontNode"]) --> N1["P001 | Ahmad Salleh (68) | next"]
    N1 --> N2["P002 | Siti Farah (28, Pregnant) | next"]
    N2 --> NullPtr(["nullptr"])
    Rear(["rearNode"]) --> N2
```

*Figure 2. Singly linked list pointer state inside the Priority Queue after registering two priority patients.*

Memory safety receives explicit attention through RAII ownership semantics. The destructor `~CustomerQueue()` invokes `clear()`, which repeatedly calls `dequeue()` until every heap node is released. Copy construction and copy assignment are explicitly deleted (`= delete`) so that two queue instances can never accidentally alias the same raw pointers and trigger double deletion. Table 1 summarizes the asymptotic time and space complexity of each queue operation in this implementation.

| Operation | Time Complexity | Auxiliary Space | Implementation Mechanism |
| :--- | :--- | :--- | :--- |
| `enqueue(customer)` | $O(1)$ | $O(1)$ | Allocates one node and updates `rearNode->next` directly |
| `dequeue(servedOut)` | $O(1)$ | $O(1)$ | Advances `frontNode`, resets `rearNode` if empty, frees old node |
| `peek(nextOut)` | $O(1)$ | $O(1)$ | Reads `frontNode->data` without mutating links |
| `isEmpty()` / `getSize()` | $O(1)$ | $O(1)$ | Returns pointer check or cached `count` integer |
| `display(out, title)` | $O(n)$ | $O(1)$ | Single forward traversal from `frontNode` to `nullptr` |
| `clear()` / Destructor | $O(n)$ | $O(1)$ | Iteratively dequeues and deallocates all $n$ waiting nodes |

*Table 1. Time and space complexity of custom `CustomerQueue` operations for $n$ waiting patients.*

Choosing a singly linked list over a fixed capacity array removes arbitrary waiting room limits and avoids the $O(n)$ element shifting penalty of naive array queues. While a circular array achieves $O(1)$ operations with stronger cache locality, it requires either a hard capacity ceiling or periodic $O(n)$ reallocation when patient volume spikes. Because outpatient arrivals fluctuate across clinic hours, dynamic linked allocation matches the domain cleanly with modest pointer overhead per node.

### 1.4 Priority Queue Logic

Clinic triage requires serving vulnerable patients ahead of routine visitors without discarding chronological fairness among equally prioritized individuals. `ClinicQueueManager` realizes this policy through a two queue architecture composed of `priorityQueue` and `normalQueue`. Upon registration, `qualifiesForPriority(age, isPregnant)` evaluates two eligibility rules: whether the patient is a senior citizen aged 60 or above, or whether a female patient is pregnant. A domain invariant inside `addCustomer()` forces `effectivePregnant` to `false` whenever gender is not `Female`, preventing inconsistent clinical records even if the manager API is called directly from external code.

Patients satisfying either condition receive a `P` prefixed ticket (`P001`, `P002`, and so forth) and enter `priorityQueue` in $O(1)$ time. Standard patients receive an `N` prefixed ticket and enter `normalQueue` in $O(1)$ time. When the receptionist invokes `serveNextCustomer()`, the manager checks `!priorityQueue.isEmpty()` first. Only after `priorityQueue` drains completely does service resume from the front of `normalQueue`. If a new senior citizen or pregnant patient arrives while standard patients remain waiting, the newly arrived priority patient immediately moves to the front of the next service cycle while still waiting behind any earlier priority arrivals.

Comparing architectural alternatives clarifies why two separate FIFO queues outperform a single modified queue for two tier triage. Inserting a priority patient into a single linked list requires scanning past existing priority nodes to locate the boundary before the first normal patient, degrading worst case enqueue performance to $O(n)$. A binary heap priority queue supports arbitrary numeric urgency levels in $O(\log n)$ time, yet requires tie breaking timestamps to preserve FIFO order and adds unnecessary structural complexity when only two priority classes exist (Cormen et al., 2022). Two separate linked queues achieve $O(1)$ enqueue and $O(1)$ dequeue while keeping tie breaking naturally deterministic. One known limitation of strict non preemptive priority queuing is potential starvation of standard patients during sustained surges of priority arrivals (Shortle et al., 2018); in a production hospital setting, this trade off would be mitigated through an ageing threshold or a ratio scheduler such as serving one normal patient after every three consecutive priority consultations.

### 1.5 Program Execution Screenshots and Testing

Functional correctness was verified both through an interactive terminal demonstration and through an automated test suite spanning six test scenarios. Figures 3 through 7 capture unaltered terminal output from a live execution session exercising patient registration, priority classification, queue visualization, priority first serving, empty queue protection, input error recovery, and session exit reporting.

![Adding Normal and Senior Citizen Priority Patients](screenshots/01_add_normal_and_senior_priority.png)

*Figure 3. Main menu display followed by registering a standard patient (`N001`, Daniel Tan, age 29) and a senior citizen priority patient (`P001`, Ahmad Salleh, age 68).*

![Adding Pregnant Priority and Second Normal Patients](screenshots/02_add_pregnant_and_normal_patients.png)

*Figure 4. Registering a pregnant female priority patient (`P002`, Siti Farah, age 28) and a non pregnant female standard patient (`N002`, Nurul Aina, age 34).*

![Displaying Current Priority and Normal Queues](screenshots/03_display_current_queue.png)

*Figure 5. Current queue dashboard displaying both the Priority Queue (`P001`, `P002`) and Normal Queue (`N001`, `N002`), live counts, and the next patient indicator (`P001`).*

![Serving Priority Patients First Then Normal Queue](screenshots/04_serve_priority_first_and_fifo.png)

*Figure 6. Sequential serving proving that `P001` and `P002` are served in FIFO order ahead of `N001`, after which `N001` is served from the Normal Queue.*

![Remaining Queue, Empty Queue Notice, Input Validation, and Exit Summary](screenshots/05_empty_queue_validation_and_exit.png)

*Figure 7. Queue status with one patient remaining (`N002`), serving `N002`, graceful empty queue underflow notice, invalid menu input recovery (`9` and `abc`), and final session summary on exit.*

Alongside visual inspection, six automated verification suites validated boundary conditions, invariants, error handling, and high volume scalability. Table 2 documents each test case, its input conditions, expected outcome, and observed result.

| Test ID | Verification Scope | Input / Scenario | Expected Outcome | Result |
| :--- | :--- | :--- | :--- | :--- |
| TC01 | Empty Queue Safety | Call `peekNextCustomer()` and `serveNextCustomer()` on fresh manager | Both return `false`; counts remain zero without crashing | Pass |
| TC02 | Normal FIFO & Age 59 Boundary | Add 3 non priority patients aged 29, 34, and 59; serve all 3 | Assigned `N001` to `N003`; served strictly in arrival order | Pass |
| TC03 | Priority Triage & Invariants | Mix normal, age 60 senior, pregnant female, male with pregnant flag, age 74 senior | Senior (`P001`, `P003`) and pregnant female (`P002`) served first; male pregnancy flag ignored | Pass |
| TC04 | Dynamic Preemption | Serve 1 of 2 normal patients, then add a pregnant patient (`P001`) | `P001` preempts `N002` and is served before `N002` | Pass |
| TC05 | Console Validation Lifecycle | Feed invalid menu (`9`, `abc`), empty name, ages `-5` and `150`, invalid gender (`X`), invalid pregnancy (`maybe`), then valid flow | Every invalid input rejected with clear message; valid patient registered, served, and summarized | Pass |
| TC06 | High Volume Stress | Enqueue 5,000 patients (1,000 priority, 4,000 normal) and dequeue all 5,000 | All 1,000 priority served before 4,000 normal; zero crashes or leaks | Pass |

*Table 2. Automated test verification matrix confirming correctness, boundary safety, and scalability.*

---

## 2. Self Reflective Component

### 2.1 Understanding and Approach

Selecting the clinic waiting list domain made the priority requirement feel grounded in genuine operational ethics rather than an arbitrary classroom constraint. At a fast food counter or ticket booth, letting senior citizens or pregnant visitors jump ahead of earlier customers is uncommon and can cause friction, whereas outpatient clinics routinely triage elderly and expectant patients for clinical safety. Modeling a clinic also gave natural purpose to every required attribute: patient name identifies the call out, age drives the senior citizen threshold, gender gates the pregnancy question so the prompt remains contextually sensible, and service type distinguishes general consultations from specialist or pharmacy visits.

Planning began on paper before writing a single line of C++ code. I first mapped the responsibilities into three distinct layers: raw linked list node manipulation (`CustomerQueue`), business triage rules (`ClinicQueueManager`), and terminal interaction (`ClinicConsoleApp`). Separating those concerns early meant I could verify every pointer transition and triage rule programmatically before adding formatted ASCII tables or menu loops. Designing the data structures around strict encapsulation also made it straightforward to obey the no global variables rule while keeping function signatures concise.

Two main design challenges surfaced during planning. The first involved keeping console input resilient against accidental typos such as entering letters where an integer age is expected, or leaving a blank patient name. Standard extraction with `std::cin >>` frequently leaves stray newline characters in the stream buffer and enters a fail state on non numeric tokens. Reading complete lines via `std::getline` and parsing integers through an isolated `std::istringstream` eliminated stream corruption completely. The second challenge was ensuring that priority patients maintained internal FIFO fairness without sacrificing constant time performance; adopting two parallel linked queues resolved both requirements cleanly.

### 2.2 Execution and Debugging

Correctness testing followed a layered strategy combining unit level assertions with full interactive walkthroughs. Once the core classes compiled cleanly under strict compiler warnings (`-Wall -Wextra -pedantic -Werror`), I wrote an automated test driver covering boundary ages (59 versus 60), empty queue underflow, dynamic preemption when a priority patient arrives mid session, invalid user inputs across every prompt, and a 5,000 patient stress run. Running the compiled binary interactively afterward verified that table column widths, spacing, and user prompts remained legible on an ordinary terminal screen.

Three specific defects appeared during development and testing, each teaching a practical lesson. First, an early draft of `CustomerQueue::dequeue()` advanced `frontNode` correctly when removing the last remaining node, yet forgot to reset `rearNode` to `nullptr`. Under single queue testing this stayed hidden until a subsequent `enqueue()` attempted to dereference the freed `rearNode`, exposing a classic dangling pointer bug. Adding an explicit check (`if (frontNode == nullptr) rearNode = nullptr;`) eliminated the defect permanently. Second, initially prompting every patient for pregnancy status produced an awkward user experience for male patients and allowed contradictory states; gating the prompt on `gender == "Female"` in the UI and enforcing the same invariant inside `ClinicQueueManager::addCustomer()` resolved both usability and data integrity issues. Third, testing very long patient names initially shifted the right side of the ASCII queue table out of alignment; adding controlled truncation with an ellipsis (`...`) for display names exceeding 18 characters kept every row cleanly aligned.

### 2.3 Learning and Insights

Building the Queue ADT directly from linked nodes clarified the gap between understanding FIFO conceptually and implementing it reliably in a manual memory language like C++. Textbooks summarize `enqueue` and `dequeue` in a few lines of pseudocode, yet translating those diagrams into production C++ forces disciplined attention to empty queue transitions, single element edge cases, destructor cleanup, and disabling unsafe shallow copies. Comparing the two queue strategy against single queue insertion also made Big O analysis tangible: seeing how maintaining a second pointer pair drops insertion from $O(n)$ to $O(1)$ reinforced why data structure choice directly shapes algorithmic scalability (Weiss, 2014).

Beyond queue mechanics, this assessment sharpened my structured debugging and modular engineering habits. Isolating I/O streams by injecting `std::istream&` and `std::ostream&` into `ClinicConsoleApp` allowed me to replay complex invalid input sequences automatically in milliseconds instead of retyping test inputs manually after every edit. Approaching problems by defining invariants first, writing small single purpose functions, and proving edge cases with assertions has significantly improved both my coding speed and my confidence in verifying software correctness.

### 2.4 Application and Real World Relevance

Queue data structures underpin far more than physical waiting rooms. Hospital emergency departments use multi tier triage queues to separate life threatening trauma from routine outpatient care, while operating system kernels rely on multi level feedback queues to schedule CPU time slices across interactive processes and background daemons. Network routers buffer incoming packets in FIFO and priority queues to protect real time voice or video traffic from bulk file transfers during congestion, and modern web platforms depend on message broker queues to absorb traffic spikes without dropping customer transactions (Shortle et al., 2018).

Several practical extensions would move this console prototype closer to a deployable clinic management tool. Introducing priority ageing, where standard patients automatically promote to the priority tier after waiting beyond a configurable threshold such as 45 minutes, would prevent starvation during heavy priority surges. Adding file based or SQLite persistence would preserve active queues and daily analytics across power outages or shift changes. Supporting multiple concurrent consultation rooms, recording arrival timestamps to calculate real waiting times, and adding search or cancellation by ticket ID would further align the software with real outpatient workflows.

---

## References

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4th ed.). The MIT Press.

Shortle, J. F., Thompson, J. M., Gross, D., & Harris, C. M. (2018). *Fundamentals of queueing theory* (5th ed.). Wiley.

Weiss, M. A. (2014). *Data structures and algorithm analysis in C++* (4th ed.). Pearson.

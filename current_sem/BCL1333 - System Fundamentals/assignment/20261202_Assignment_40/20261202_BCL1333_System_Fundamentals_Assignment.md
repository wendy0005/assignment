# BCL1333 System Fundamentals — Continuous Assessment 40% (Assignment)

Student Name: Chan Jing Yi | Student ID: SUOL2500321

<!-- page: 1 -->
# 1. Task 1: Parallel Computing and Multicore Systems

## 1.1 Investigation and Explanation

Sequential processing executes instructions one after another on a single processing unit, where each image in a batch must finish its transformation pipeline before the next image begins. Parallel computing divides that workload across multiple processing units so that independent operations execute simultaneously, reducing total wall clock time for large collections (IBM, 2024a). Multicore processors provide the physical hardware foundation for this model by integrating two or more independent execution cores onto a single silicon die, allowing each core to fetch, decode, and execute its own instruction stream while sharing higher levels of integrated cache and main memory pathways (Hennessy and Patterson, 2019).

In an image processing application, sequential execution processes image $I_1$ through $I_n$ along a single timeline, leaving additional processor cores idle. Parallel execution on a multicore processor distributes disjoint subsets of images across available cores concurrently, which directly addresses the throughput bottleneck as batch size grows. Figure 1 illustrates the structural difference between sequential and parallel execution for a batch of four images across a quad core processor.

```mermaid
flowchart LR
    subgraph Sequential["Sequential (1 Core)"]
        direction LR
        S1["Image 1"] --> S2["Image 2"] --> S3["Image 3"] --> S4["Image 4"]
    end
    subgraph Parallel["Parallel (4 Cores)"]
        direction TB
        D["Image Batch Dispatcher"] --> P1["Core 1: Image 1"]
        D --> P2["Core 2: Image 2"]
        D --> P3["Core 3: Image 3"]
        D --> P4["Core 4: Image 4"]
        P1 --> M["Result Aggregator"]
        P2 --> M
        P3 --> M
        P4 --> M
    end
```

<p class="caption">Figure 1. Sequential versus parallel image processing across a quad core architecture.</p>

## 1.2 Application Design

Data parallelism provides the strongest architectural fit for batch image processing because the same filtering, resizing, or colour conversion operations repeat across independent image files (IBM, 2024a). Under a thread pool architecture sized to the number of physical CPU cores, a coordinator thread places input image paths into a thread safe work queue. Each worker thread, scheduled by the operating system onto a distinct physical core, dequeues an image, decodes its pixel buffer in thread local memory, applies the required transformations, and writes the processed output directly to disk or a designated output buffer.

Dividing the workload at the granularity of individual images avoids fine grained locking between threads, because each image is independent of the others. Where an individual image is exceptionally large, tile based partitioning can split a single frame into horizontal strips processed by separate cores, though per image distribution remains simpler and avoids boundary pixel synchronization for standard batches. After all worker threads complete their assigned tasks, the coordinator joins the threads, aggregates completion statuses, logs any failed files, and compiles a single summary manifest for the application.

<!-- page: 2 -->
## 1.3 Performance Analysis

To evaluate scalability before committing engineering effort, Table 1 presents a hypothetical performance comparison between sequential and parallel execution on a quad core processor ($N = 4$). The model assumes each image requires 100 ms of pure computation, a fixed sequential initialization and result aggregation overhead of 50 ms per batch ($T_{\text{serial}} = 50\text{ ms}$), and a modest thread scheduling and I/O contention overhead of 5% on the parallel portion. Under these assumptions, sequential time is $T_s = 50 + 100k\text{ ms}$ for $k$ images, whereas parallel time is $T_p = 50 + \frac{100k}{4} \times 1.05\text{ ms}$, with speedup $S = \frac{T_s}{T_p}$.

<p class="caption">Table 1. Hypothetical performance comparison between sequential and parallel image processing (4 cores).</p>

| Workload Size (Images) | Sequential Time (ms) | Parallel Time (ms) | Speedup ($S$) | Parallel Efficiency ($S / 4$) |
| :--- | :--- | :--- | :--- | :--- |
| 10 images | 1,050 | 312.5 | 3.36x | 84.0% |
| 100 images | 10,050 | 2,675.0 | 3.76x | 94.0% |
| 1,000 images | 100,050 | 26,300.0 | 3.80x | 95.1% |

Performance improvement does not remain constant across all workload sizes; instead, speedup increases with batch size and asymptotically approaches a ceiling below 4.00x. At 10 images, the fixed 50 ms startup and aggregation cost represents 16% of total parallel runtime, depressing speedup to 3.36x. At 1,000 images, that serial fraction becomes negligible relative to the parallel workload, lifting efficiency to 95.1%, yet the 5% synchronization and I/O contention penalty still prevents ideal linear scaling.

## 1.4 Limitations and Recommendations

Amdahl's Law establishes that the sequential fraction of a program caps maximum achievable speedup regardless of how many cores are added (Amdahl, 1967). In an image processing pipeline, reading large files from a single mechanical or saturated SSD, decoding metadata serially, and writing outputs back to shared storage form a serial I/O bottleneck that restricts scaling once CPU cores outpace disk bandwidth. Cache coherence traffic and memory bus contention present a second limitation: when multiple cores simultaneously stream large pixel buffers through shared L3 cache and main memory, bus saturation stalls execution units and erodes per core throughput (Hennessy and Patterson, 2019).

Despite these constraints, the company should adopt parallel processing for its image processing application. Batch image workloads exhibit high data parallelism with minimal inter task dependencies, allowing a straightforward thread pool implementation to achieve more than threefold throughput gains on standard quad core hardware. Pairing parallel worker threads with asynchronous buffered I/O will further protect against storage bottlenecks as image volumes grow.

<!-- page: 3 -->
# 2. Task 2: Virtualization and System Performance

## 2.1 Virtualization Proposal

To eliminate software conflicts across multiple programming subjects, the university computer laboratory should deploy a Type 2 hosted virtualization setup on each lab workstation, using a stable host operating system such as Ubuntu Linux or Windows 11 paired with a hosted hypervisor such as Oracle VirtualBox or VMware Workstation. In this architecture, the host operating system manages physical hardware drivers, networking, and workstation peripherals, while the hypervisor runs as a software layer that abstracts physical CPU cores, RAM, and storage into isolated virtual hardware profiles (IBM, 2024b). Each subject receives its own preconfigured virtual machine containing a dedicated guest operating system, compiler toolchain, database engine, and library versions tailored to that module. Figure 2 illustrates the layered relationship between physical hardware, host OS, hypervisor, and subject specific virtual machines.

```mermaid
flowchart TB
    subgraph VMs["Isolated Subject Virtual Machines"]
        direction LR
        VM1["VM 1: Java & Web Lab<br/>Guest OS: Ubuntu 24.04"]
        VM2["VM 2: Systems & C Lab<br/>Guest OS: Debian 12"]
        VM3["VM 3: Database Lab<br/>Guest OS: Windows / Linux"]
    end
    H["Type 2 Hypervisor (VirtualBox / VMware Workstation)"]
    Host["Host Operating System (Lab Workstation OS)"]
    HW["Physical Hardware (CPU, RAM, NVMe SSD, NIC)"]
    VM1 --> H
    VM2 --> H
    VM3 --> H
    H --> Host
    Host --> HW
```

<p class="caption">Figure 2. Proposed Type 2 virtualization architecture for the university computer laboratory.</p>

## 2.2 Benefits and Limitations

Software isolation is the primary operational advantage of virtualization in a shared laboratory. Because each guest OS operates within an encapsulated virtual disk and memory space, conflicting runtimes such as incompatible Python, Java, or C++ library versions remain strictly separated across modules (IBM, 2024c). Resource sharing allows a single physical workstation to host multiple course environments without repartitioning drives, while snapshot and golden image cloning let technicians reset a corrupted student environment to a clean baseline in seconds.

Virtualization also introduces measurable limitations. Every guest OS consumes dedicated RAM and storage, and translating instructions through a Type 2 hypervisor and host OS adds CPU and disk I/O overhead compared with native execution (IBM, 2024b). Hardware requirements therefore rise: workstations require hardware assisted virtualization extensions such as Intel VT-x or AMD-V, at least 16 GB of RAM, and fast NVMe solid state storage to prevent noticeable lag during compilation or debugging sessions.

<!-- page: 4 -->
## 2.3 System Performance Analysis

Allocating virtual CPU (vCPU) cores, memory, and storage directly governs responsiveness inside a guest VM. Overcommitting vCPUs beyond physical core availability causes hypervisor scheduling contention, whereas underallocating RAM forces both the guest OS and host OS to swap memory pages to disk, severely degrading build and IDE performance. Table 2 presents a theoretical analysis comparing three VM resource allocation scenarios on a lab workstation equipped with an 8 core CPU, 16 GB RAM, and a 512 GB NVMe SSD.

<p class="caption">Table 2. Theoretical comparison of virtual machine resource allocation scenarios.</p>

| Scenario | Resource Configuration | Expected Performance | Possible Limitations |
| :--- | :--- | :--- | :--- |
| Low Allocation (Minimal) | 1 vCPU, 2 GB RAM, 20 GB dynamic virtual disk | Slow boot and heavy UI lag; compilation and IDE indexing stall frequently due to paging | Severe memory thrashing when running modern IDEs; dynamic disk fragmentation reduces write speed |
| Balanced Allocation (Recommended) | 4 vCPUs, 8 GB RAM, 40 GB fixed size virtual disk | Smooth desktop responsiveness, fast compilation, and stable execution while leaving 8 GB RAM for host OS | Running two heavy VMs simultaneously on one workstation will exhaust host memory |
| High Allocation (Aggressive) | 6 vCPUs, 12 GB RAM, 60 GB fixed size virtual disk | Near native single VM compute speed for intensive builds or local database workloads | Leaves only 4 GB RAM for host OS, risking host swapping, thermal throttling, and background stalls |

Based on this theoretical analysis, the balanced configuration of 4 vCPUs, 8 GB RAM, and a 40 GB fixed size virtual disk is recommended for the university laboratory. It provides sufficient memory and parallel build capacity for modern IDEs such as IntelliJ IDEA while preserving adequate host OS headroom for background management agents and display rendering. Using a fixed size virtual disk rather than a dynamically expanding image also eliminates allocation pauses during student lab sessions.

## 2.4 Final Recommendation

The university should adopt virtualization for its computer laboratories. Although virtualization increases baseline RAM and storage requirements and introduces minor hypervisor overhead, the elimination of cross subject software conflicts, rapid golden image deployment, and instant snapshot recovery substantially reduce laboratory maintenance costs. Students gain consistent, reproducible environments across every workstation, directly supporting reliable practical coursework across multiple programming subjects.

<!-- page: 5 -->
# 3. Task 3: System Level Programming: Error Handling and Debugging

## 3.1 Program Development and Debugging

A Java console application, `IntegerDivisionApp`, was developed in IntelliJ IDEA to accept two integers from standard input and compute the integer quotient, remainder, and exact floating point result. During initial development, a common starter code syntax error was identified where the `Scanner` declaration omitted the `new` keyword and closing semicolon (`Scanner scanner = Scanner(System.in)`), alongside an unclosed `try` block brace. Correcting the instantiation to `Scanner scanner = new Scanner(System.in);` and balancing block delimiters resolved the compile time syntax errors before execution.

```java
import java.util.InputMismatchException;
import java.util.Scanner;

public class IntegerDivisionApp {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        boolean continueRunning = true;

        System.out.println("=== College Integer Division Utility ===");

        while (continueRunning) {
            try {
                System.out.print("Enter the dividend (integer): ");
                int dividend = scanner.nextInt();

                System.out.print("Enter the divisor (integer): ");
                int divisor = scanner.nextInt();

                if (divisor == 0) {
                    System.out.println("Error: Division by zero is undefined. Please enter a non-zero divisor.");
                } else {
                    int quotient = dividend / divisor;
                    int remainder = dividend % divisor;
                    double exactResult = (double) dividend / divisor;

                    System.out.printf("Result: %d / %d = %d (remainder %d), exact value = %.4f%n",
                            dividend, divisor, quotient, remainder, exactResult);
                }
            } catch (InputMismatchException ex) {
                System.out.println("Error: Invalid input detected. Please enter valid whole integers only.");
                scanner.nextLine();
            } catch (ArithmeticException ex) {
                System.out.println("Error: Arithmetic failure occurred (" + ex.getMessage() + ").");
            }

            System.out.print("Do you want to perform another division? (y/n): ");
            String choice = scanner.next().trim().toLowerCase();
            if (!choice.equals("y") && !choice.equals("yes")) {
                continueRunning = false;
            }
        }

        System.out.println("Program terminated cleanly. Goodbye.");
        scanner.close();
    }
}
```

<!-- page: 6 -->
## 3.2 Error Handling Design

Defensive validation and structured exception handling work together to prevent unexpected termination. An explicit conditional check (`if (divisor == 0)`) intercepts zero divisors before division executes, printing a meaningful diagnostic message to the user, while a `catch (ArithmeticException ex)` block remains as a secondary safeguard (Oracle, 2024a). Non integer inputs such as alphabetic characters or decimal strings cause `Scanner.nextInt()` to throw `InputMismatchException`, which is caught to display a clear error prompt and clear the offending token from the input stream (Oracle, 2024b; Oracle, 2024c). Valid integer inputs bypass both error paths and report the quotient, remainder, and four decimal place floating point result.

## 3.3 Testing and Debugging

Five test cases were designed and executed against the compiled program to verify normal execution, division by zero, invalid non integer input, negative boundary values, and zero dividend handling. Table 3 summarizes the inputs, expected outputs, actual outputs, and verification results.

<p class="caption">Table 3. Test cases and execution results for IntegerDivisionApp.</p>

| Test ID | Scenario | Input (`dividend`, `divisor`) | Expected Output | Actual Output | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC1 | Normal valid input | `20`, `4` | Quotient `5`, remainder `0`, exact `5.0000` | `Result: 20 / 4 = 5 (remainder 0), exact value = 5.0000` | Pass |
| TC2 | Division by zero | `15`, `0` | Meaningful zero divisor error message without crash | `Error: Division by zero is undefined. Please enter a non-zero divisor.` | Pass |
| TC3 | Invalid text input | `abc` | Meaningful invalid integer error message and recovery | `Error: Invalid input detected. Please enter valid whole integers only.` | Pass |
| TC4 | Negative boundary input | `-17`, `5` | Quotient `-3`, remainder `-2`, exact `-3.4000` | `Result: -17 / 5 = -3 (remainder -2), exact value = -3.4000` | Pass |
| TC5 | Zero dividend boundary | `0`, `7` | Quotient `0`, remainder `0`, exact `0.0000` | `Result: 0 / 7 = 0 (remainder 0), exact value = 0.0000` | Pass |

<!-- page: 7 -->
## 3.4 Evidence and Debugging Reflection

Figure 3 shows the compiled program executing all five test cases cleanly in the terminal without unhandled exceptions. During testing of TC3, an infinite loop bug was initially observed when `InputMismatchException` was caught: `Scanner.nextInt()` leaves the invalid token `"abc"` inside the input buffer when it throws an exception, causing subsequent loop iterations to reread the same invalid token repeatedly (Oracle, 2024b). Adding `scanner.nextLine();` inside the `catch (InputMismatchException ex)` block flushed the malformed token from the buffer, allowing the continuation prompt and subsequent iterations to execute cleanly.

<div class="figure" id="java-screenshot-placeholder"></div>

<p class="caption">Figure 3. Terminal execution screenshot of IntegerDivisionApp across all five test cases.</p>

# References

Amdahl, G.M. (1967) ‘Validity of the single processor approach to achieving large scale computing capabilities’, AFIPS Conference Proceedings, 30, pp. 483–485.

Hennessy, J.L. and Patterson, D.A. (2019) Computer Architecture: A Quantitative Approach. 6th edn. Cambridge, MA: Morgan Kaufmann.

IBM (2024a) What is parallel computing?. Available at: https://www.ibm.com/think/topics/parallel-computing (Accessed: 2 December 2026).

IBM (2024b) What is a hypervisor?. Available at: https://www.ibm.com/think/topics/hypervisors (Accessed: 2 December 2026).

IBM (2024c) What is virtualization?. Available at: https://www.ibm.com/think/topics/virtualization (Accessed: 2 December 2026).

Oracle (2024a) Class ArithmeticException (Java SE 21). Available at: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ArithmeticException.html (Accessed: 2 December 2026).

Oracle (2024b) Class InputMismatchException (Java SE 21). Available at: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/InputMismatchException.html (Accessed: 2 December 2026).

Oracle (2024c) Class Scanner (Java SE 21). Available at: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Scanner.html (Accessed: 2 December 2026).
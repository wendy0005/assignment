# BCL1333 System Fundamentals Assignment 40%

Chan Jing Yi · SUOL2500321

# Assessment Criteria from the Brief

The table reproduces the criterion titles and marks published in the assignment brief. The SPARK assignment entry did not provide a separate rubric.

| Task | Assessment criterion | Marks |
| --- | --- | ---: |
| 1 | Investigation and explanation | 8 |
| 1 | Application design | 8 |
| 1 | Performance analysis | 8 |
| 1 | Limitations and recommendations | 6 |
| 2 | Virtualization proposal | 8 |
| 2 | Benefits and limitations | 6 |
| 2 | System performance analysis | 10 |
| 2 | Final recommendation | 6 |
| 3 | Program development and debugging | 10 |
| 3 | Error handling | 12 |
| 3 | Testing and debugging | 10 |
| 3 | Evidence and code quality | 8 |
| | **Total** | **100** |

<!-- page: 1 -->
# 1. Parallel Computing and Multicore Systems

## 1.1 Investigation and Explanation

The image processor currently finishes one image before starting the next. Its images can be resized, filtered or converted independently, so multiple worker threads can apply the same operation to different images at the same time. This is data parallelism. A multicore processor supplies separate execution cores for those workers while sharing resources such as main memory. The operating system schedules runnable workers on available cores (IBM, 2024).

```mermaid
flowchart TB
    subgraph S["Sequential · one worker"]
        direction LR
        S1["Image 1"] --> S2["Image 2"] --> S3["Image 3"] --> S4["Image 4"]
    end
    subgraph P["Parallel · four workers"]
        direction TB
        Q["Queue of independent images"] --> P1["Core 1 · Image 1"]
        Q --> P2["Core 2 · Image 2"]
        Q --> P3["Core 3 · Image 3"]
        Q --> P4["Core 4 · Image 4"]
        P1 --> M["Files and ordered manifest"]
        P2 --> M
        P3 --> M
        P4 --> M
    end
```

<p class="caption">Figure 1. Sequential and parallel execution of four independent images.</p>

## 1.2 Application Design

Assign a unique input index and output path to each image. A coordinator feeds image paths into a bounded queue and starts a pool of four workers as the initial configuration for a workstation with four physical cores. Each worker takes the next available image, decodes it into its own buffer, applies the transformation, and writes the result to its assigned path. Pulling work from the shared queue allows a worker that finishes a small image to take another while a larger one is still processing.

Each worker returns the input index, output path and completion status. The coordinator waits for all tasks to finish and writes a manifest sorted by input index. A corrupt image produces a failure entry with its input path, allowing the batch to retain successfully processed files. Keeping a bounded queue and separate output paths limits memory pressure and avoids write conflicts.

<!-- page: 2 -->
## 1.3 Performance Analysis

Table 1 presents hypothetical end to end timings. The model assumes four physical cores, 100 ms per image on one worker, 50 ms per batch for setup and manifest creation, and an extra 40 ms to start and dispatch the parallel workers. Each parallel wave takes 105 ms, including an assumed 5% overhead. Image tasks are indivisible and take equal time. Therefore, a batch of 10 images needs three waves across four cores.

For a batch of n images, sequential time is Tₛ = 50 + 100n ms. Parallel time is Tₚ = 90 + 105 × ceil(n / 4) ms. The ceil function rounds up to the next whole number. For 10 images, Tₛ = 1,050 ms and Tₚ = 90 + (105 × 3) = 405 ms. Dividing Tₛ by Tₚ gives a speedup of 2.59.

<p class="caption">Table 1. Hypothetical sequential and four core performance.</p>

| Images | Sequential time (ms) | Parallel time (ms) | Speedup |
| ---: | ---: | ---: | ---: |
| 1 | 150 | 195 | 0.77× |
| 10 | 1,050 | 405 | 2.59× |
| 100 | 10,050 | 2,715 | 3.70× |
| 1,000 | 100,050 | 26,340 | 3.80× |

The speedup changes as the workload grows. A single image leaves three workers idle. The model adds 40 ms for starting and dispatching the pool and 5 ms in per-wave overhead, so parallel execution takes 45 ms longer. At 100 images the fixed costs account for a smaller share of the total, so the speedup reaches 3.70×. It approaches 400 / 105 ≈ 3.81 for large workloads in this model. Real gains may level off sooner as I/O and memory contention increase.

## 1.4 Limitations and Recommendation

The first limitation is serial work and coordination. Reading the input list, dispatching tasks and writing the final manifest consume time outside the parallel transformation. Amdahl (1967) shows how serial work constrains overall speedup. Uneven image sizes can also leave the last worker active while the others are idle.

The second limitation is shared bandwidth. Several workers decoding large images can saturate the same storage device or memory bus. More workers can then increase contention without producing more completed images per second. The company should pilot a bounded worker pool for batch jobs, measure end to end time and memory on representative files with one, two and four workers, and keep sequential processing for small batches if measured startup costs outweigh the gain.

<!-- page: 3 -->
# 2. Virtualization and System Performance

## 2.1 Virtualization Proposal

The university should deploy Oracle VirtualBox as a hosted hypervisor on Windows 11 lab workstations. The host OS manages physical devices and runs the hypervisor. The hypervisor presents virtual processors, memory, disks and network adapters to each VM. A VM is an isolated software computer built from those virtual devices. Its guest OS runs the programming tools independently of the host and other guests (Oracle, n.d.).

```mermaid
flowchart TB
    A["Java lab VM<br/>Ubuntu · JDK and IDE"] --> V["Hosted hypervisor · Oracle VirtualBox"]
    B["Systems lab VM<br/>Debian · C compiler and debugger"] --> V
    C["Database lab VM<br/>Ubuntu · SQL server and client"] --> V
    V --> H["Host OS · Windows 11"]
    H --> P["Workstation hardware · CPU, RAM, SSD and network"]
```

<p class="caption">Figure 2. Workstation virtualization with a separate guest environment for each subject.</p>

## 2.2 Benefits and Limitations

Separate guest images allow the Java, systems and database subjects to keep their own software and library versions. Each class launches the relevant VM while the host remains available for the next class. Students can test installations inside a guest without modifying the host setup. Shared folders and network access still need deliberate configuration because they create connections between environments.

Technicians can distribute a standard image and use a clean snapshot or replacement copy to restore a damaged VM. They still need to patch the host, hypervisor and guest images and reserve disk space for snapshots. Running guests compete for physical CPU, memory and storage throughput. The proposed lab should verify hardware virtualization support, measure host memory use and retain SSD capacity for images, snapshots and student files (Oracle, n.d.).

<!-- page: 4 -->
## 2.3 System Performance Analysis

Table 2 is a theoretical comparison for an eight core workstation with 16 GB RAM, a 512 GB NVMe SSD and one active Linux guest. vCPUs help when builds can run multiple tasks at once. Guest RAM determines how much of the IDE, compiler and database can stay resident. The virtual disk capacity limits how many tools and projects fit, while host SSD activity and disk allocation influence responsiveness during builds and updates (Oracle, n.d.).

<p class="caption">Table 2. Expected performance for three VM configurations on the assumed workstation.</p>

| Scenario | vCPU, RAM, disk | Expected performance | Main limitation |
| --- | --- | --- | --- |
| Basic | 1 vCPU, 2 GB, 20 GB dynamic | Adequate for a shell and small C programs | IDE indexing and database work may trigger guest paging. The volume can fill after updates. |
| Balanced | 4 vCPUs, 8 GB, 40 GB fixed | Supports IDE indexing, parallel builds and modest local databases | Leaves about 8 GB before host and hypervisor use. One active guest is the practical default. |
| High | 6 vCPUs, 12 GB, 60 GB fixed | More capacity for a large build or larger database | Leaves about 4 GB before overhead. Host pressure can erase the performance gain. |

A dynamic disk grows as data is written, conserving initial host disk space. A fixed disk reserves its capacity in advance, simplifying capacity planning for consistently used lab images. The balanced configuration gives the guest room for a typical IDE and enough vCPUs to benefit from builds that support concurrent tasks. It also leaves more headroom for the host than the high configuration (Oracle, n.d.).

## 2.4 Final Recommendation

Adopt hosted virtualization with the balanced configuration as the default and keep the basic guest for command line sessions. Start with one active VM per workstation. During a pilot, record launch and build times, observe host memory pressure and verify free SSD capacity after creating snapshots. Maintain a versioned baseline for each subject so staff can update tools centrally and students can recover a consistent environment after installation or configuration errors.

<!-- page: 5 -->
# 3. Error Handling and Debugging in Java

## 3.1 Program Development and Debugging

The starter condition `if (denominator = 0)` assigns zero and produces an integer expression. Java requires a boolean condition, so compilation fails with `int cannot be converted to boolean`. Using `denominator == 0` compares the value with zero and produces a boolean. A second issue appears after compilation: with two `int` operands, `7 / 2` evaluates to `3` before assignment to a `double`. Casting the numerator before division yields `3.5` (Oracle, 2025a).

```java
import java.util.InputMismatchException;
import java.util.Locale;
import java.util.NoSuchElementException;
import java.util.Scanner;

public class DivisionProgram {
    public static void main(String[] args) {
        try (Scanner input = new Scanner(System.in).useLocale(Locale.ROOT)) {
            int numerator = readInteger(input, "first integer (numerator)");
            int denominator = readInteger(input, "second integer (divisor)");

            if (denominator == 0) {
                System.out.println("Error: Division by zero is not allowed.");
                return;
            }

            double result = (double) numerator / denominator;
            System.out.println("Division result: " + result);
        } catch (InputMismatchException exception) {
            System.out.println("Error: Enter a whole number in the Java int range.");
        } catch (NoSuchElementException exception) {
            System.out.println("Error: Input ended before two integers were entered.");
        }
    }

    private static int readInteger(Scanner input, String label) {
        System.out.print("Enter the " + label + ": ");
        return input.nextInt();
    }
}
```

<!-- page: 6 -->
## 3.2 Error Handling

A conditional check intercepts a zero divisor before the calculation. The `Scanner.nextInt()` calls are inside a `try` block. The first catch handles `InputMismatchException`, which covers letters, decimal tokens and values outside the supported integer range. The second handles exhausted input. The more specific catch appears first because `InputMismatchException` extends `NoSuchElementException`. The scanner is closed by the resource block (Oracle, 2025b).

## 3.3 Testing and Debugging

Each row represents a separate run. The expected and actual columns show the final output line, excluding the input prompts. Table 3 includes a fractional result to expose truncation and a valid integer boundary to check the conversion before division.

<p class="caption">Table 3. Input, expected output and actual Java execution results.</p>

| Case | Input | Expected output | Actual output | Result |
| --- | --- | --- | --- | --- |
| Exact division | 20, 4 | Division result: 5.0 | Division result: 5.0 | Pass |
| Fractional division | 7, 2 | Division result: 3.5 | Division result: 3.5 | Pass |
| Zero divisor | 15, 0 | Error: Division by zero is not allowed. | Error: Division by zero is not allowed. | Pass |
| Letters | 8, abc | Error: Enter a whole number in the Java int range. | Error: Enter a whole number in the Java int range. | Pass |
| Decimal token | 2.5, 3 | Error: Enter a whole number in the Java int range. | Error: Enter a whole number in the Java int range. | Pass |
| Integer boundary | -2147483648, -1 | Division result: 2.147483648E9 | Division result: 2.147483648E9 | Pass |
| Missing divisor | 8, EOF | Error: Input ended before two integers were entered. | Error: Input ended before two integers were entered. | Pass |

<!-- page: 7 -->
## 3.4 Execution Evidence

The IntelliJ IDEA Run console shows the result for 7 divided by 2 and a normal exit. The seven cases were also executed from the IntelliJ IDEA terminal to check the expected results and the handling of invalid or incomplete input.

![Figure 3. Fractional division in the IntelliJ IDEA Run console.](report_sources/idea_fractional_run.png)

Figure 3. Fractional division in the IntelliJ IDEA Run console.

![Figure 4. Seven test cases in the IntelliJ IDEA terminal.](report_sources/idea_test_results.png)

Figure 4. Seven test cases in the IntelliJ IDEA terminal.

<!-- page: 8 -->
# AI Use Declaration and References

## AI Use Declaration

ChatGPT helped draft and edit the three task sections, calculate the hypothetical timing comparison, and structure the theoretical VM comparison. It diagnosed the supplied Java starter code, provided the revised Java example, and assisted with designing and running seven tests in IntelliJ IDEA. I have reviewed, modified, and verified the report and Java code before submission.

## References

Amdahl, G.M. (1967) 'Validity of the single processor approach to achieving large scale computing capabilities', *Proceedings of the April 18–20, 1967, Spring Joint Computer Conference*, pp. 483–485. Available at: [https://www.cs.cmu.edu/~18742/papers/Amdahl1967.pdf](https://www.cs.cmu.edu/~18742/papers/Amdahl1967.pdf) (Accessed: 14 December 2026).

IBM (2024) *What is parallel computing?* Available at: [https://www.ibm.com/think/topics/parallel-computing](https://www.ibm.com/think/topics/parallel-computing) (Accessed: 14 December 2026).

Oracle (2025a) *The Java Language Specification, Java SE 25 Edition. Chapter 15. Expressions*. Available at: [https://docs.oracle.com/javase/specs/jls/se25/html/jls-15.html](https://docs.oracle.com/javase/specs/jls/se25/html/jls-15.html) (Accessed: 14 December 2026).

Oracle (2025b) *Java Platform, Standard Edition 25 API Specification. Scanner*. Available at: [https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Scanner.html](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Scanner.html) (Accessed: 14 December 2026).

Oracle (n.d.) *Oracle VM VirtualBox User Manual, Release 7.0. Configuring Virtual Machines*. Available at: [https://docs.oracle.com/en/virtualization/virtualbox/7.0/user/BasicConcepts.html](https://docs.oracle.com/en/virtualization/virtualbox/7.0/user/BasicConcepts.html) (Accessed: 14 December 2026).

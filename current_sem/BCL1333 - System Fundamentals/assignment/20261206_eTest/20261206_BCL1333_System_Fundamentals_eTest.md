# BCL1333 System Fundamentals (e-TEST)

Student Name: Chan Jing Yi | Student ID: SUOL2500321

<!-- page: 1 -->
# Question 1 (25 marks)

## a) Differentiation Between Hardware and Software (4 marks)

Hardware refers to the physical, tangible electronic and mechanical components of a computer system that perform computation, data storage, and input or output operations. Because hardware consists of physical circuitry and devices, it can wear out over time and is modified by repairing, replacing, or upgrading parts. Two examples of hardware are the Central Processing Unit (CPU) and Random Access Memory (RAM).

Software refers to the logical, intangible collection of computer programs, instructions, and data that direct hardware on how to process information and complete tasks. Unlike hardware, software does not experience physical wear and is modified through updates, patches, or reinstallation. Two examples of software are an operating system (such as Microsoft Windows or Linux) and an online student registration web application.

## b) Functions of the Four Major Components of a Computer System (8 marks)

**Input unit:** The input unit accepts raw data and user commands from the external environment, such as a student typing registration details on a keyboard or clicking options with a mouse. It converts these physical actions into binary electrical signals that the computer can store and process.

**Central Processing Unit (CPU):** The CPU serves as the primary processing engine of the computer by fetching, decoding, and executing program instructions. It carries out arithmetic and logical operations through its Arithmetic Logic Unit (ALU) while its Control Unit (CU) coordinates data movement and timing across all connected components.

**Memory unit:** The memory unit stores program instructions, active input data, intermediate results, and processed information for rapid access during execution. Main memory (RAM) holds currently executing programs and working data temporarily, whereas secondary storage preserves academic records and files persistently.

**Output unit:** The output unit receives processed binary results from memory or the CPU and translates them into human readable forms. In a university laboratory, a monitor displays registration confirmations and exam interfaces, while a printer produces physical copies of academic receipts.

## c) Sequence of Operations from Student Input to Screen Display (6 marks)

1. **Data entry:** The student types personal information, such as name, student ID, and course selection, using a keyboard and mouse connected to the laboratory computer.
2. **Input conversion and transfer:** The input unit converts each keystroke and mouse click into binary signals and transmits them through the operating system's input drivers across the system bus into main memory (RAM).
3. **Instruction fetch and decode:** The CPU Control Unit fetches the registration application's instructions from memory, decodes them into control signals, and loads the student's input values from RAM into CPU registers.
4. **Processing and validation:** The CPU Arithmetic Logic Unit and Control Unit validate the entered fields, verify format rules and completeness, construct the registration record, and update the academic record in memory and storage.
5. **Output preparation:** The CPU generates the formatted confirmation message and writes the visual display data into memory and the graphics buffer.
6. **Screen display:** The output unit (display controller and monitor) converts the processed binary image data into visible text and interface elements displayed on the screen.

## d) Three Differences Between System Software and Application Software (6 marks)

| Criterion | System Software | Application Software |
| :--- | :--- | :--- |
| **Primary purpose** | Manages, controls, and coordinates computer hardware resources while providing an operating platform for other programs. | Performs specific end user tasks such as student registration, document editing, or taking digital examinations. |
| **Execution and dependency** | Starts automatically during system boot and runs continuously in the background; a computer cannot operate without it. | Runs on top of system software and is launched only when required by the user. |
| **Hardware interaction** | Interacts directly with physical hardware components (CPU, memory, and I/O devices) with minimal direct user intervention. | Interacts primarily with users through a graphical or web interface and relies on system software to access hardware. |

**Relevant examples:** An example of system software is an operating system such as Microsoft Windows or Linux. An example of application software is a web browser (such as Google Chrome) or an online student registration portal.

## e) Characteristic Distinguishing a Computer System from a Basic Electronic Calculator (1 mark)

A computer system is **programmable and general purpose**, meaning it can store and execute different software programs to perform diverse tasks such as online learning, record management, and network communication, whereas a basic electronic calculator is a fixed function device restricted to predefined arithmetic calculations.

<!-- page: 2 -->
# Question 2 (25 marks)

## a) Truth Table for the Automated Access Control System (6 marks)

Students are granted entry ($Y = 1$) only when they hold a valid student identification card ($A = 1$) and the laboratory is available ($B = 1$). All four input combinations are shown below.

| $A$ (Valid Student ID) | $B$ (Laboratory Available) | $Y$ (Access Granted) |
| :---: | :---: | :---: |
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

## b) Boolean Expression Representing the Access Control System (3 marks)

$$Y = A \cdot B$$

(Equivalently written as $Y = AB$.)

## c) Required Logic Gate and Justification (4 marks)

The logic gate required to implement the access control condition is a **two input AND gate**.

An AND gate is appropriate because it produces a HIGH output ($Y = 1$, access granted) if and only if all of its inputs are HIGH ($A = 1$ and $B = 1$). This matches the laboratory policy requiring both a valid student ID card and laboratory availability simultaneously. Whenever either condition is false (an invalid card or the laboratory being under maintenance), the AND gate outputs LOW ($Y = 0$), ensuring access is denied.

## d) Simplification of the Boolean Expression (6 marks)

Given:

$$Y = (A \cdot B) + (\bar{A} \cdot B)$$

**Step 1 (Distributive Law):** Factor out the common variable $B$:

$$Y = B \cdot (A + \bar{A})$$

**Step 2 (Complement Law):** Apply the identity $A + \bar{A} = 1$:

$$Y = B \cdot 1$$

**Step 3 (Identity Law):** Apply the identity $B \cdot 1 = B$:

$$Y = B$$

**Simplified expression:** $Y = B$.

## e) Binary to Decimal Conversion of $(10110110)_2$ (6 marks)

Assign positional weights of powers of $2$ from left (most significant bit, $2^7$) to right (least significant bit, $2^0$):

| Bit Position | $2^7$ | $2^6$ | $2^5$ | $2^4$ | $2^3$ | $2^2$ | $2^1$ | $2^0$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Place Value** | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
| **Binary Digit** | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 |
| **Product** | 128 | 0 | 32 | 16 | 0 | 4 | 2 | 0 |

**Calculation:**

$$(10110110)_2 = (1 \times 2^7) + (0 \times 2^6) + (1 \times 2^5) + (1 \times 2^4) + (0 \times 2^3) + (1 \times 2^2) + (1 \times 2^1) + (0 \times 2^0)$$

$$= (1 \times 128) + (0 \times 64) + (1 \times 32) + (1 \times 16) + (0 \times 8) + (1 \times 4) + (1 \times 2) + (0 \times 1)$$

$$= 128 + 0 + 32 + 16 + 0 + 4 + 2 + 0 = 182$$

**Decimal equivalent:** $(10110110)_2 = 182_{10}$.

<!-- page: 3 -->
# Question 3 (25 marks)

## a) Functions of CPU Components (6 marks)

**i. Arithmetic Logic Unit (ALU):** The ALU executes all arithmetic calculations (such as addition, subtraction, multiplication, and division) and logical or comparison operations (such as AND, OR, NOT, greater than, less than, and equal to) on binary operands held in CPU registers.

**ii. Control Unit (CU):** The CU directs and coordinates all activities inside the processor and across the wider system. It fetches program instructions from memory, decodes them into timing and control signals, and manages the flow of data among the ALU, registers, memory, and input or output devices.

**iii. Registers:** Registers are ultra fast, small capacity storage locations built directly inside the CPU. They temporarily hold active instructions, memory addresses, data operands, and intermediate results so that the ALU and CU can access them within a single clock cycle.

## b) CPU Execution Time for Processor A (5 marks)

**Given:**

1. $\text{Instruction Count} = 1.2 \text{ billion} = 1.2 \times 10^9 \text{ instructions}$
2. $\text{Average CPI} = 2 \text{ cycles per instruction}$
3. $\text{Clock Rate} = 2.5 \text{ GHz} = 2.5 \times 10^9 \text{ cycles per second}$

**Formula:**

$$\text{CPU Time}_A = \frac{\text{Instruction Count} \times \text{CPI}}{\text{Clock Rate}}$$

**Calculation:**

$$\text{CPU Time}_A = \frac{(1.2 \times 10^9) \times 2}{2.5 \times 10^9} = \frac{2.4 \times 10^9}{2.5 \times 10^9} = \frac{2.4}{2.5} = 0.96 \text{ seconds}$$

**Execution time for Processor A:** $0.96 \text{ seconds}$.

## c) CPU Execution Time for Processor B (5 marks)

**Given:**

1. $\text{Instruction Count} = 1.2 \text{ billion} = 1.2 \times 10^9 \text{ instructions}$
2. $\text{Average CPI} = 1.5 \text{ cycles per instruction}$
3. $\text{Clock Rate} = 3.0 \text{ GHz} = 3.0 \times 10^9 \text{ cycles per second}$

**Calculation:**

$$\text{CPU Time}_B = \frac{(1.2 \times 10^9) \times 1.5}{3.0 \times 10^9} = \frac{1.8 \times 10^9}{3.0 \times 10^9} = \frac{1.8}{3.0} = 0.60 \text{ seconds}$$

**Execution time for Processor B:** $0.60 \text{ seconds}$.

## d) Performance Comparison and Percentage Improvement (5 marks)

**Better performing processor:** **Processor B** performs better because it executes the same program in $0.60 \text{ seconds}$, which is shorter than Processor A's execution time of $0.96 \text{ seconds}$.

**Percentage improvement in execution time:**

$$\text{Percentage Improvement} = \frac{\text{CPU Time}_A - \text{CPU Time}_B}{\text{CPU Time}_A} \times 100\%$$

$$= \frac{0.96 - 0.60}{0.96} \times 100\% = \frac{0.36}{0.96} \times 100\% = 0.375 \times 100\% = 37.5\%$$

Processor B achieves a **37.5% reduction (improvement) in execution time** compared with Processor A (corresponding to a speedup factor of $0.96 / 0.60 = 1.6\times$).

## e) Two Factors Other Than Clock Rate That Influence Processor Performance (4 marks)

**Number of processor cores (multicore architecture):** Integrating multiple independent cores onto a single processor chip enables parallel execution of multiple threads or processes at the same time. This increases overall throughput for multitasking and computationally intensive workloads without requiring higher clock frequencies.

**Cache memory size and hierarchy (L1, L2, and L3 cache):** Larger and faster on chip caches store frequently used instructions and data close to the execution units. By reducing how often the CPU must wait on slower main memory accesses, effective caching lowers average CPI and minimizes pipeline stall cycles.

<!-- page: 4 -->
# Question 4 (25 marks)

## a) Memory Components Ordered from Fastest to Slowest Access Speed (5 marks)

1. **CPU Registers** (Fastest)
2. **Cache Memory**
3. **RAM**
4. **Solid State Drive (SSD)**
5. **Hard Disk Drive (HDD)** (Slowest)

## b) Two Reasons Cache Memory Is Placed Between the CPU and Main Memory (4 marks)

**Bridging the speed gap between CPU and main memory:** Modern processors execute instructions much faster than main memory (DRAM) can supply data. Placing high speed SRAM cache between the CPU and RAM reduces processor stall cycles by delivering frequently needed instructions and data at speeds much closer to the CPU clock rate.

**Exploiting locality of reference:** Programs repeatedly access recently used instructions or variables (temporal locality) and access data stored in adjacent memory addresses (spatial locality). Cache intercepts memory requests and keeps copies of these active blocks close to the CPU, lowering average memory access time and reducing traffic on the main memory bus.

## c) Differentiation Between RAM and Secondary Storage (6 marks)

| Criterion | RAM (Main Memory) | Secondary Storage (SSD / HDD) |
| :--- | :--- | :--- |
| **i. Data retention** | Volatile; all stored data and instructions are lost immediately when electrical power is removed. | Nonvolatile; retains files, operating systems, and databases persistently even when powered off. |
| **ii. Access speed** | Very fast electronic random access (nanoseconds), directly addressable by the CPU. | Significantly slower access (microseconds for SSDs to milliseconds for HDDs); data must be loaded into RAM before CPU processing. |
| **iii. Purpose** | Acts as active working memory that temporarily holds currently running programs, operating system components, and active data during execution. | Provides high capacity, long term storage for permanent files, installed applications, backups, and enterprise records. |

## d) Average Memory Access Time (AMAT) Calculation (5 marks)

**Given:**

1. $\text{Hit Time (Cache access time)} = 5 \text{ ns}$
2. $\text{Miss Penalty (Main memory access time)} = 80 \text{ ns}$
3. $\text{Hit Rate (Cache hit ratio)} = 90\% = 0.90$

**Step 1:** Calculate the Miss Rate:

$$\text{Miss Rate} = 1 - \text{Hit Rate} = 1 - 0.90 = 0.10 \text{ (or } 10\%\text{)}$$

**Step 2:** Apply the AMAT formula:

$$\text{AMAT} = \text{Hit Time} + (\text{Miss Rate} \times \text{Miss Penalty})$$

$$\text{AMAT} = 5 \text{ ns} + (0.10 \times 80 \text{ ns})$$

$$\text{AMAT} = 5 \text{ ns} + 8 \text{ ns} = 13 \text{ ns}$$

**Average Memory Access Time (AMAT):** $13 \text{ ns}$.

## e) Comparison of SSD and HDD Based on Two Advantages Each (5 marks)

**Two advantages of Solid State Drive (SSD):**

1. **Superior access speed and lower latency:** Because SSDs store data in electronic NAND flash memory with no moving mechanical parts, they deliver much faster read and write speeds, shorter boot times, and rapid random data access compared with HDDs.
2. **Higher physical durability and lower power consumption:** Without spinning magnetic platters or moving read and write heads, SSDs resist mechanical shock and vibration more effectively, consume less electrical power, generate less heat, and operate silently.

**Two advantages of Hard Disk Drive (HDD):**

1. **Lower cost per gigabyte:** HDDs are significantly more affordable per unit of storage capacity, making them economical for organizations that must archive massive volumes of long term data.
2. **High single drive capacity and sustained write endurance:** HDDs offer very large capacities at low cost and do not suffer from NAND flash program and erase cell wear limits in the same manner as SSDs, making them well suited for continuous bulk storage and archival backups.

# BCL1313 Algorithms and Complexity: Test (20%)

**Course Name:** Algorithms and Complexity  
**Course Code:** BCL1313  
**Programme:** Bachelor of Computer Science (Hons)  
**Semester:** Sep to Dec 2026  
**Assessment:** Test (20%, Total 100 Marks)  
**Student Name:** Chan Jing Yi  
**Student ID:** SUOL2500321  
**Date:** 12 December 2026  

---

## Question 1 (25 Marks)

### (a) Selection and Justification of Suitable Data Structures (10 Marks)

#### i) Mobile application allowing users to undo the most recent action performed (2 Marks)

**Most Suitable Data Structure:** **Stack**

An undo feature reverses user operations strictly in reverse chronological order, requiring the most recently performed action to be reversed before any earlier action. A stack enforces this Last In, First Out (LIFO) discipline natively by pushing each completed action onto the top of the stack and popping the top entry in constant time $O(1)$ whenever the user triggers an undo command.

#### ii) Company policy where the most recently hired employee is the first to be dismissed during downsizing (2 Marks)

**Most Suitable Data Structure:** **Stack**

A "last hired, first fired" workforce policy maps directly onto the Last In, First Out (LIFO) behaviour of a stack. Each newly hired employee record is pushed onto the top of the stack upon onboarding, and whenever downsizing is required, the pop operation retrieves and removes the most recently hired employee directly from the top in $O(1)$ time.

#### iii) System managing student records with frequent insertion and deletion in the middle of the collection (2 Marks)

**Most Suitable Data Structure:** **Linked List**

Frequent insertions and deletions in interior positions perform poorly on arrays because shifting all subsequent elements in contiguous memory requires $O(n)$ data movement per operation. A linked list stores each student record in an independently allocated node connected via pointers; once the target location is reached, inserting or removing a record requires only $O(1)$ pointer updates without relocating any other student records in memory.

#### iv) Music streaming platform storing 10,000 songs with frequent access by index number (2 Marks)

**Most Suitable Data Structure:** **Array**

An array stores elements in contiguous memory locations, enabling direct random access to any song by its index in constant time $O(1)$ through simple base address arithmetic. Since the collection size is known (10,000 songs) and index based lookup is the dominant operation, an array vastly outperforms a linked list, which requires $O(n)$ sequential traversal, and a stack, which permits access only at the top element.

#### v) Research lab maintaining experimental results in chronological order with occasional insertion between existing records (2 Marks)

**Most Suitable Data Structure:** **Linked List**

Preserving chronological ordering while inserting newly processed results between existing records requires dynamic growth and flexible insertion at arbitrary interior positions. A linked list accommodates these intermediate insertions cleanly by rewiring node pointers rather than shifting all later experimental entries, while allocating memory on demand as additional results accumulate.

---

### (b) The LIFO Principle of a Stack and Real World Examples (5 Marks)

A stack is a linear Abstract Data Type (ADT) whose access is restricted to a single designated end known as the **top**. Under the **Last In, First Out (LIFO)** principle, the most recently inserted element is always the first element to be removed, whereas the earliest element inserted remains at the bottom until every element placed above it has been popped. Core operations consist of `push` (inserting an item onto the top), `pop` (removing and returning the top item), and `peek` (inspecting the top item without removing it), each executing in $O(1)$ time.

Two real world computing scenarios where a stack is the most appropriate data structure are as follows:

1. **Web Browser Navigation History (Back Button):** Whenever a user navigates from one webpage to another, the browser pushes the current URL onto a history stack. Clicking the Back button pops the most recently visited page from the top of the stack, immediately returning the user to the preceding page in exact reverse order of visitation.
2. **Program Execution Call Stack (Function Calls and Recursion):** When a program invokes a function or recursive method, the runtime environment pushes an activation record (stack frame) containing parameters, local variables, and the return address onto the call stack. Because the most recently called function must finish executing before control returns to its caller, popping its frame upon completion restores the exact execution state of the calling routine.

---

### (c) Manual Transformation of Infix Expression to Postfix Form (10 Marks)

**Given Infix Expression:**

`(A - 2 * (B + C) - D * E) * F`

#### Method 1: Step by Step Precedence and Associativity Transformation

Operator precedence places parentheses `(...)` highest, followed by multiplication `*`, and then addition `+` and subtraction `-`. Operators of equal precedence (`+` and `-`, or multiple `*`) associate strictly from left to right.

1. **Evaluate the innermost parentheses `(B + C)`:**  
   Convert `B + C` to postfix `B C +`.  
   Intermediate expression: `(A - 2 * [B C +] - D * E) * F`

2. **Apply multiplication `*` inside the outer parentheses from left to right:**  
   First multiplication: `2 * [B C +]` becomes `2 B C + *`.  
   Second multiplication: `D * E` becomes `D E *`.  
   Intermediate expression: `(A - [2 B C + *] - [D E *]) * F`

3. **Apply subtraction `-` inside the outer parentheses from left to right:**  
   First subtraction: `A - [2 B C + *]` becomes `A 2 B C + * -`.  
   Second subtraction: `[A 2 B C + * -] - [D E *]` becomes `A 2 B C + * - D E * -`.  
   The outer parentheses are now fully resolved.  
   Intermediate expression: `[A 2 B C + * - D E * -] * F`

4. **Apply the remaining outer multiplication `*`:**  
   `[A 2 B C + * - D E * -] * F` becomes `A 2 B C + * - D E * - F *`.

#### Method 2: Complete Manual Stack Trace Verification

| Step | Token | Action Performed | Operator Stack (Bottom to Top) | Postfix Output |
| :--- | :---: | :--- | :--- | :--- |
| 1 | `(` | Push `(` onto stack | `(` | *(empty)* |
| 2 | `A` | Append operand `A` to output | `(` | `A` |
| 3 | `-` | Top is `(`; push `-` | `( -` | `A` |
| 4 | `2` | Append operand `2` to output | `( -` | `A 2` |
| 5 | `*` | `*` has higher precedence than `-`; push `*` | `( - *` | `A 2` |
| 6 | `(` | Push `(` onto stack | `( - * (` | `A 2` |
| 7 | `B` | Append operand `B` to output | `( - * (` | `A 2 B` |
| 8 | `+` | Top is `(`; push `+` | `( - * ( +` | `A 2 B` |
| 9 | `C` | Append operand `C` to output | `( - * ( +` | `A 2 B C` |
| 10 | `)` | Pop `+` to output; pop and discard `(` | `( - *` | `A 2 B C +` |
| 11 | `-` | Pop `*` (higher prec.), pop `-` (equal prec., left assoc.); push `-` | `( -` | `A 2 B C + * -` |
| 12 | `D` | Append operand `D` to output | `( -` | `A 2 B C + * - D` |
| 13 | `*` | `*` has higher precedence than `-`; push `*` | `( - *` | `A 2 B C + * - D` |
| 14 | `E` | Append operand `E` to output | `( - *` | `A 2 B C + * - D E` |
| 15 | `)` | Pop `*` and `-` to output; pop and discard `(` | *(empty)* | `A 2 B C + * - D E * -` |
| 16 | `*` | Stack is empty; push `*` | `*` | `A 2 B C + * - D E * -` |
| 17 | `F` | Append operand `F` to output | `*` | `A 2 B C + * - D E * - F` |
| 18 | End | Pop remaining `*` to output | *(empty)* | `A 2 B C + * - D E * - F *` |

*Table 1. Manual stack trace for converting `(A - 2 * (B + C) - D * E) * F` into postfix form.*

**Final Postfix Expression:** `A 2 B C + * - D E * - F *`

---

## Question 2 (25 Marks)

### (a) Definition of a Linked List and Comparison with Arrays (5 Marks)

A **linked list** is a dynamic linear data structure composed of a sequence of independent elements called **nodes**. In a singly linked list, each node contains two fields: a **data** field that holds the stored value, and a **next** pointer (reference) that stores the memory address of the subsequent node in the list. Entry to the list is maintained through a special pointer called `head` pointing to the first node, while the final node stores `NULL` in its `next` field to signify the end of the sequence.

| Comparison Criterion | Singly Linked List | Array |
| :--- | :--- | :--- |
| **Memory Allocation** | Dynamic and noncontiguous; individual nodes are allocated on the heap as needed and freed upon removal, with extra per node memory overhead for storing the `next` pointer. | Static (or fixed block) and contiguous; all elements occupy a single unbroken block of memory whose capacity must be allocated in advance or reallocated and copied when resized. |
| **Access Time** | Sequential access only; reaching the $i$th element requires following pointers from `head` one node at a time, taking $O(n)$ time in the average and worst cases ($O(1)$ only at `head`). | Direct random access; the address of any element `arr[i]` is computed immediately from the base address and index offset, taking $O(1)$ constant time. |

*Table 2. Comparison of singly linked lists and arrays across memory allocation and access time.*

---

### (b) Traversal in a Linked List and the Role of Pointers (5 Marks)

**Traversal** is the systematic process of visiting every node in a linked list sequentially from the first node to the last in order to display, search, count, or process the stored values. Because nodes are scattered across noncontiguous heap locations rather than placed side by side, traversal relies entirely on pointers to navigate from one node to the next.

The **`head` pointer** anchors the structure by holding the address of the first node; it must never be overwritten during traversal, otherwise the reference to the start of the list would be lost. Instead, a temporary traversal pointer (commonly named `current` or `temp`) is initialized to `head`. Inside a loop that repeats while `current != NULL`, the algorithm accesses the node's payload (`current->data`) and then advances the pointer by executing `current = current->next`, replacing the current address with the memory address stored inside the node's link field. Once `current` follows the `next` field of the last node and becomes `NULL`, the loop terminates cleanly. Every node is visited exactly once, yielding $O(n)$ time complexity and $O(1)$ auxiliary space.

---

### (c) Insertion of `newNode` at the End of a Singly Linked List (8 Marks)

Given the singly linked list `head -> [10] -> [20] -> [30 | NULL]` and a new node `newNode = [40 | NULL]`, inserting `newNode` at the end proceeds through the following steps:

1. **Initialize `newNode`:** Create `newNode` with data value `40` and ensure `newNode->next = NULL`, since it will become the new final node of the list.
2. **Handle Empty List Case:** Check whether `head == NULL`. If the list were empty, assign `head = newNode` and stop. Here, `head` points to node `10`, so the list is nonempty.
3. **Set Traversal Pointer:** Initialize a temporary pointer `temp = head` so `temp` points to node `10` without modifying `head`.
4. **Traverse to the Final Node:** Loop while `temp->next != NULL`, advancing `temp = temp->next`. Starting at node `10`, `temp->next` points to `20` (not `NULL`), so `temp` advances to `20`. At node `20`, `temp->next` points to `30` (not `NULL`), so `temp` advances to `30`. At node `30`, `temp->next` is `NULL`, so the loop terminates with `temp` pointing to the last node (`30`).
5. **Link `newNode` to the Last Node:** Assign `temp->next = newNode`. Node `30`'s `next` field now points to node `40` instead of `NULL`, while node `40`'s `next` field remains `NULL`.

@@SVG_Q2C@@

*Figure 1. Pointer traversal and insertion of `newNode` (40) at the end of the singly linked list.*

---

### (d) Doubly Linked List Music Playlist Operations (7 Marks)

#### i) Doubly Linked List State After Each Operation (3 Marks)

Each node in the doubly linked list stores a `prev` pointer, the song title, and a `next` pointer. Operations 1 through 7 transform the playlist as illustrated below:

1. **Add "Song A" at the start:** `NULL <- [Song A] -> NULL` (`head = Song A`, `tail = Song A`).
2. **Add "Song B" at the end:** `NULL <- [Song A] <-> [Song B] -> NULL` (`head = Song A`, `tail = Song B`).
3. **Add "Song C" after "Song A":** `NULL <- [Song A] <-> [Song C] <-> [Song B] -> NULL` (`head = Song A`, `tail = Song B`).
4. **Delete "Song B":** `NULL <- [Song A] <-> [Song C] -> NULL` (`head = Song A`, `tail = Song C`).
5. **Move to the next song from "Song A":** Following `next` from Song A sets `current = Song C`.
6. **Add "Song D" at the end:** `NULL <- [Song A] <-> [Song C] <-> [Song D] -> NULL` (`head = Song A`, `tail = Song D`, `current = Song C`).
7. **Move to the previous song from the current song:** Following `prev` from Song C sets `current = Song A`.

@@SVG_Q2D@@

*Figure 2. Doubly linked list state after each of the seven playlist operations, showing `prev` and `next` pointers, `head`, `tail`, and `current`.*

#### ii) Current Song After Step 7 (2 Marks)

The current song after step 7 is **"Song A"**. In step 5, moving forward from Song A positioned `current` at Song C. Appending Song D at the tail in step 6 left `current` unchanged at Song C. In step 7, traversing `current = current->prev` moved back one node from Song C to **Song A**.

#### iii) Current Song After Moving Forward Two Songs (2 Marks)

Starting from `current = Song A` in the playlist `Song A <-> Song C <-> Song D`:

1. **First move forward (`current = current->next`):** moves from Song A to **Song C**.
2. **Second move forward (`current = current->next`):** moves from Song C to **Song D**.

The resulting current song is **"Song D"**.

---

## Question 3 (25 Marks)

### (a) Distinction Between a Binary Tree and a Binary Search Tree (5 Marks)

A **binary tree** is a general position oriented hierarchical data structure in which every node has at most two children, designated as the left child and the right child, with **no ordering constraint** governing the relationship between node values. Because values may appear anywhere in the hierarchy, searching for a specific target requires examining up to all $n$ nodes in $O(n)$ time.

A **binary search tree (BST)** is a specialized value oriented binary tree that enforces a strict ordering invariant at every node $n$: every key in $n$'s left subtree is smaller than $n$'s key, every key in $n$'s right subtree is larger than $n$'s key, and both subtrees are themselves valid binary search trees. This ordering allows search, insertion, and deletion to discard roughly half the remaining nodes at each step, achieving $O(\log n)$ average time complexity on balanced trees (degrading to $O(n)$ if skewed), and guarantees that an inorder traversal outputs all keys in sorted ascending order.

| Structure | Key Structural Rule | Real World Example |
| :--- | :--- | :--- |
| **Binary Tree** | At most two children per node; no value ordering required. | **Arithmetic Expression Tree** in compilers and calculators, where internal nodes hold operators (`+`, `*`) and leaves hold operands, preserving evaluation hierarchy by position. |
| **Binary Search Tree** | At most two children per node; left subtree keys $<$ node key $<$ right subtree keys. | **Database Index or Compiler Symbol Table**, enabling fast ordered key lookup, range queries, and alphabetically sorted retrieval of identifiers. |

*Table 3. Structural distinction and real world applications of binary trees and binary search trees.*

---

### (b) Binary Search Tree Construction for `C, O, N, F, E, R, E, N, C, E` (5 Marks)

Using alphabetical ordering (`A < B < ... < Z`) and the strict Binary Search Tree definition where each node's value is strictly greater than all values in its left subtree and strictly less than all values in its right subtree (so duplicate keys are not inserted as separate nodes), the insertion sequence proceeds as follows:

1. **Insert `C`:** Tree is empty; `C` becomes the **root**.
2. **Insert `O`:** `O > C` $\rightarrow$ insert `O` as the **right child of `C`**.
3. **Insert `N`:** `N > C`, `N < O` $\rightarrow$ insert `N` as the **left child of `O`**.
4. **Insert `F`:** `F > C`, `F < O`, `F < N` $\rightarrow$ insert `F` as the **left child of `N`**.
5. **Insert `E`:** `E > C`, `E < O`, `E < N`, `E < F` $\rightarrow$ insert `E` as the **left child of `F`**.
6. **Insert `R`:** `R > C`, `R > O` $\rightarrow$ insert `R` as the **right child of `O`**.
7. **Insert `E` (duplicate):** `E` already exists in the tree $\rightarrow$ ignored (duplicate count for `E` becomes 2).
8. **Insert `N` (duplicate):** `N` already exists in the tree $\rightarrow$ ignored (duplicate count for `N` becomes 2).
9. **Insert `C` (duplicate):** `C` already exists in the tree $\rightarrow$ ignored (duplicate count for `C` becomes 2).
10. **Insert `E` (duplicate):** `E` already exists in the tree $\rightarrow$ ignored (duplicate count for `E` becomes 3).

Verification via inorder traversal yields `C, E, F, N, O, R`, which is strictly sorted alphabetically. *(Note: If an alternative convention permitting duplicates in the right subtree via $\ge$ is used, the second `E` attaches as the right child of `E`, the second `N` attaches as the right child of `N`, the second `C` attaches as the left child of the first `E`, and the third `E` attaches as the right child of the second `E`, as shown alongside the primary strict BST in Figure 3.)*

@@SVG_Q3B@@

*Figure 3. Binary Search Tree constructed from `C, O, N, F, E, R, E, N, C, E` under the strict unique key definition (left) and the alternative right subtree duplicate convention (right).*

---

### (c) Resulting Binary Trees from ADT Operations (6 Marks)

Tracing the given Binary Tree ADT statements sequentially produces `treeB`, `treeA`, and the combined tree `myTree`:

1. **Construction of `treeB`:** Executing `treeB.setRootData(9)` sets the root of `treeB` to `9`, while `treeB.attachLeft(10)` and `treeB.attachRight(8)` attach `10` as the left child and `8` as the right child of `9`. Next, `treeB.getLeftSubTree().attachLeft(2)` attaches `2` as the left child of `10` (leaving the right child of `10` empty), and `treeB.getLeftSubTree().getLeftSubTree().attachLeft(5)` together with `...attachRight(3)` attach `5` (left) and `3` (right) as children of `2`. Finally, `treeB.getRightSubTree().attachLeft(6)` and `...attachRight(7)` attach `6` (left) and `7` (right) as children of `8`.

2. **Construction of `treeA`:** Executing `treeA.setRootData(1)` sets the root of `treeA` to `1`, and `treeA.attachLeft(2)` together with `treeA.attachRight(3)` attach `2` (left) and `3` (right) as children of `1`.

3. **Construction of `myTree`:** Executing `BinaryTree myTree(4, treeA, treeB)` creates a new root node `4` with `treeA` as its left subtree and `treeB` as its right subtree.

@@SVG_Q3C@@

*Figure 4. Resulting binary trees `treeA`, `treeB`, and the final combined binary tree `myTree`.*

---

### (d) Preorder, Inorder, and Postorder Traversals of Figure 2 (9 Marks)

From Figure 2, the binary tree consists of 9 nodes structured as follows: root `U` has left child `S` (with left child `R` and right child `T`) and right child `V` (whose right child is `W`, whose left child is `X`, whose right child is `Y`, whose left child is `Z`).

1. **Preorder Traversal (Root, Left, Right):** Visit root `U`, then traverse the left subtree rooted at `S` (`S`, `R`, `T`), and finally traverse the right subtree rooted at `V` (`V`, right to `W`, left to `X`, right to `Y`, left to `Z`).  
   **Preorder Sequence:** **`U, S, R, T, V, W, X, Y, Z`**

2. **Inorder Traversal (Left, Root, Right):** Traverse the left subtree rooted at `S` (`R`, `S`, `T`), visit root `U`, and then traverse the right subtree rooted at `V` (empty left child, visit `V`, move right to `W`, traverse left subtree `X` as `X`, `Z`, `Y`, and finally visit `W`).  
   **Inorder Sequence:** **`R, S, T, U, V, X, Z, Y, W`**

3. **Postorder Traversal (Left, Right, Root):** Traverse the left subtree rooted at `S` (`R`, `T`, `S`), then descend the right subtree through `V -> W -> X -> Y -> Z` and visit bottom up as `Z`, `Y`, `X`, `W`, `V`, before finally visiting root `U`.  
   **Postorder Sequence:** **`R, T, S, Z, Y, X, W, V, U`**

---

## Question 4 (25 Marks)

*Observation on Figure 3:* Although the printed caption of Figure 3 reads "Undirected Graph", every edge in the diagram is explicitly drawn with a directional red arrowhead, defining a **directed graph** with 9 vertices $\{A, B, C, D, E, F, G, H, I\}$ and 11 directed edges: $(A, B)$, $(B, C)$, $(C, D)$, $(C, E)$, $(C, F)$, $(D, G)$, $(E, H)$, $(E, I)$, $(H, D)$, $(H, G)$, and $(H, I)$. The primary solutions below follow the directed edges depicted in the figure (where row indicates source vertex and column indicates destination vertex). For completeness, the corresponding undirected interpretation is noted alongside each part.

### (a) Adjacency Matrix Representation (10 Marks)

In the $9 \times 9$ adjacency matrix $M$ below, entry $M[u][v] = 1$ if a directed edge exists from vertex $u$ (row) to vertex $v$ (column), and $0$ otherwise.

| From \ To | **A** | **B** | **C** | **D** | **E** | **F** | **G** | **H** | **I** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | 0 | **1** | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **B** | 0 | 0 | **1** | 0 | 0 | 0 | 0 | 0 | 0 |
| **C** | 0 | 0 | 0 | **1** | **1** | **1** | 0 | 0 | 0 |
| **D** | 0 | 0 | 0 | 0 | 0 | 0 | **1** | 0 | 0 |
| **E** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **1** | **1** |
| **F** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **G** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **H** | 0 | 0 | 0 | **1** | 0 | 0 | **1** | 0 | **1** |
| **I** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

*Table 4. Adjacency matrix for the directed graph shown in Figure 3 (11 directed edges).*

*(Note: If the arrowheads are disregarded and the graph is treated strictly as undirected per the caption, the matrix becomes symmetric by also setting $M[B][A]$, $M[C][B]$, $M[D][C]$, $M[E][C]$, $M[F][C]$, $M[G][D]$, $M[H][E]$, $M[I][E]$, $M[D][H]$, $M[G][H]$, and $M[I][H]$ to `1`, giving 22 nonzero entries.)*

---

### (b) Iterative Depth-First Search (DFS) and Breadth-First Search (BFS) from Vertex A (15 Marks)

Both traversals follow the standard iterative algorithms using a **stack** for DFS and a **queue** for BFS, selecting unvisited adjacent vertices in **alphabetical order** whenever multiple unvisited neighbours are available.

#### 1. Iterative Depth-First Search (DFS) Using a Stack

In the iterative stack based DFS algorithm, the starting vertex `A` is pushed onto the stack and marked visited. At each iteration, if the vertex on top of the stack has an unvisited adjacent vertex, the alphabetically smallest such neighbour is pushed onto the stack and marked visited immediately; if no unvisited neighbours remain, the top vertex is popped to backtrack.

| Step | Action | Stack (Bottom to Top) | Visited Sequence |
| :---: | :--- | :--- | :--- |
| 1 | Push `A`, mark `A` visited | `A` | `A` |
| 2 | Top `A` $\rightarrow$ push & visit `B` | `A, B` | `A, B` |
| 3 | Top `B` $\rightarrow$ push & visit `C` | `A, B, C` | `A, B, C` |
| 4 | Top `C` (unvisited: `D, E, F`) $\rightarrow$ push & visit `D` | `A, B, C, D` | `A, B, C, D` |
| 5 | Top `D` (unvisited: `G`) $\rightarrow$ push & visit `G` | `A, B, C, D, G` | `A, B, C, D, G` |
| 6 | Top `G` has no unvisited neighbours $\rightarrow$ pop `G` | `A, B, C, D` | `A, B, C, D, G` |
| 7 | Top `D` has no unvisited neighbours $\rightarrow$ pop `D` | `A, B, C` | `A, B, C, D, G` |
| 8 | Top `C` (unvisited: `E, F`) $\rightarrow$ push & visit `E` | `A, B, C, E` | `A, B, C, D, G, E` |
| 9 | Top `E` (unvisited: `H, I`) $\rightarrow$ push & visit `H` | `A, B, C, E, H` | `A, B, C, D, G, E, H` |
| 10 | Top `H` (unvisited: `I`; `D, G` visited) $\rightarrow$ push & visit `I` | `A, B, C, E, H, I` | `A, B, C, D, G, E, H, I` |
| 11 | Top `I` has no unvisited neighbours $\rightarrow$ pop `I` | `A, B, C, E, H` | `A, B, C, D, G, E, H, I` |
| 12 | Top `H` has no unvisited neighbours $\rightarrow$ pop `H` | `A, B, C, E` | `A, B, C, D, G, E, H, I` |
| 13 | Top `E` has no unvisited neighbours $\rightarrow$ pop `E` | `A, B, C` | `A, B, C, D, G, E, H, I` |
| 14 | Top `C` (unvisited: `F`) $\rightarrow$ push & visit `F` | `A, B, C, F` | `A, B, C, D, G, E, H, I, F` |
| 15 | Pop `F`, then `C`, then `B`, then `A` (backtrack until empty) | *(empty)* | `A, B, C, D, G, E, H, I, F` |

*Table 5. Iterative DFS trace starting from vertex `A` on Figure 3.*

**DFS Traversal Order (Directed):** **`A, B, C, D, G, E, H, I, F`**  
*(Under the undirected interpretation, vertex `G` connects back to `H`, `H` to `E`, and `E` to `I`, yielding **`A, B, C, D, G, H, E, I, F`**.)*

#### 2. Iterative Breadth-First Search (BFS) Using a Queue

In the iterative queue based BFS algorithm, vertex `A` is enqueued and marked visited. In each step, the front vertex `w` is dequeued, and all unvisited vertices adjacent to `w` are marked visited and enqueued in alphabetical order.

| Step | Action | Queue (Front to Rear) | Visited Sequence |
| :---: | :--- | :--- | :--- |
| 1 | Enqueue `A`, mark `A` visited | `A` | `A` |
| 2 | Dequeue `A`; enqueue unvisited neighbour `B` | `B` | `A, B` |
| 3 | Dequeue `B`; enqueue unvisited neighbour `C` | `C` | `A, B, C` |
| 4 | Dequeue `C`; enqueue unvisited neighbours `D, E, F` | `D, E, F` | `A, B, C, D, E, F` |
| 5 | Dequeue `D`; enqueue unvisited neighbour `G` | `E, F, G` | `A, B, C, D, E, F, G` |
| 6 | Dequeue `E`; enqueue unvisited neighbours `H, I` | `F, G, H, I` | `A, B, C, D, E, F, G, H, I` |
| 7 | Dequeue `F`; no unvisited neighbours | `G, H, I` | `A, B, C, D, E, F, G, H, I` |
| 8 | Dequeue `G`; no unvisited neighbours | `H, I` | `A, B, C, D, E, F, G, H, I` |
| 9 | Dequeue `H`; no unvisited neighbours (`D, G, I` visited) | `I` | `A, B, C, D, E, F, G, H, I` |
| 10 | Dequeue `I`; no unvisited neighbours (queue empty) | *(empty)* | `A, B, C, D, E, F, G, H, I` |

*Table 6. Iterative BFS trace starting from vertex `A` on Figure 3.*

**BFS Traversal Order:** **`A, B, C, D, E, F, G, H, I`**  
*(Both the directed and undirected interpretations produce the identical BFS visitation sequence `A, B, C, D, E, F, G, H, I`; in the undirected case, `H` is discovered one step earlier when dequeuing `D` instead of `E`, while the overall visitation order remains unchanged.)*

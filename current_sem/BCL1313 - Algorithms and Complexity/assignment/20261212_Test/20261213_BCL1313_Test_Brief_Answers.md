# BCL1313 Algorithms and Complexity

**Worked answers for a one-hour test** · Chan Jing Yi · SUOL2500321

## Question 1 · Stacks and postfix

### (a) Data structure choices

1. **Stack.** Push each action as it occurs. When the user presses Undo, pop and reverse the latest action.
2. **Stack.** Push each employee record in hiring order. Popping the top record selects the last person hired.
3. **Linked list.** To insert or delete a record in the middle, change the relevant links once the position and its predecessor are known. This avoids shifting later records.
4. **Array.** An array gives O(1) access to any of the 10,000 songs by index because the address is calculated from the base address and the index.
5. **Linked list.** Traverse to the date where the new result belongs. Link its node between the two existing records to preserve order. Finding the position may take O(n).

### (b) LIFO

Last In, First Out means the item pushed most recently is the first to be popped. A browser pushes the current page onto its back stack when the user follows a link. Pressing Back pops the last page saved. A program pushes a frame when it calls a function and pops the frame on return, so the caller can resume.

### (c) Infix to postfix

```text
Given                            (A - 2 * (B + C) - D * E) * F
B + C                            B C +
2 * (B + C)                      2 B C + *
D * E                            D E *
First subtraction                A 2 B C + * -
Second subtraction               A 2 B C + * - D E * -
Multiply the result by F         A 2 B C + * - D E * - F *
```

Convert the inner parentheses first. Then form the two products before subtracting them from A. The first subtraction must finish before the second because subtraction associates from left to right. The final multiplication comes after the outer parentheses are resolved.

<!-- pagebreak -->

## Question 2 · Linked lists

### (a) Definition and comparison

A singly linked list consists of nodes containing data and a pointer to the next node. The head points to the first node, and the last node points to NULL. Nodes can be allocated separately as needed, and each node uses extra memory for its link. Access by index takes O(n) in the worst case because the links must be followed from the head. An array stores its elements in one contiguous block and gives O(1) access by index.

### (b) Traversal

Set `current = head`. While `current != NULL`, process its data and advance with `current = current->next`. For example, in the list below, `current` points to 10, then 20, then 30, and finally NULL. The head still points to 10. A complete traversal visits each node once, taking O(n) time and O(1) extra space.

### (c) Insert 40 at the end

Start `temp` at `head` and follow the next links from 10 to 20 to 30. Stop at 30 because its next pointer is NULL. Set `temp->next = newNode` and leave `newNode->next = NULL`. For an empty list, set `head = newNode`.

```text
Before   head -> 10 -> 20 -> 30 -> NULL      newNode -> 40 -> NULL
After    head -> 10 -> 20 -> 30 -> 40 -> NULL
```

### (d) Playlist

The left arrows show previous pointers and the right arrows show next pointers.

```text
Step   List                               Current
 1     NULL <- A -> NULL
 2     NULL <- A <-> B -> NULL
 3     NULL <- A <-> C <-> B -> NULL
 4     NULL <- A <-> C -> NULL
 5     NULL <- A <-> C -> NULL             C
 6     NULL <- A <-> C <-> D -> NULL       C
 7     NULL <- A <-> C <-> D -> NULL       A
```

**(ii)** Step 5 moves from A to C. Appending D in step 6 leaves C current. Step 7 follows C’s previous pointer, so **Song A** is current.

**(iii)** Follow the next pointer twice, first from A to C and then from C to D. The result is **Song D**.

<!-- pagebreak -->

## Question 3 · Binary trees

### (a) Binary tree and binary search tree

A binary tree has at most two children per node. In an arithmetic expression tree, operators are internal nodes and operands are leaves. A binary search tree (BST) orders the keys so that all keys on the left are smaller and all keys on the right are larger. For example, a compiler can use a BST to look up identifiers by comparing the target with the current key and following the appropriate branch. An inorder traversal of a BST lists its keys in sorted order.

### (b) BST insertion

Insert C as root. O goes right of C. N goes left of O, F goes left of N, and E goes left of F. R goes right of O. For example, E is greater than C and smaller than O, N and F, so it becomes the left child of F. With strict ordering, skip the repeated E, N, C and E because they match keys already in the tree.

```text
    C
     \
      O
     / \
    N   R
   /
  F
 /
E
```

### (c) Binary tree ADT

`treeA` has root 1 and children 2 and 3. In `treeB`, root 9 has children 10 and 8. Node 10 has left child 2, which has children 5 and 3. Node 8 has children 6 and 7. Attach `treeA` on the left and `treeB` on the right of root 4 to form `myTree`.

```text
          4
        /   \
       1     9
      / \   / \
     2   3 10  8
           /   / \
          2   6   7
         / \
        5   3
```

### (d) Traversals of Figure 2

| Traversal | Rule | Sequence |
| --- | --- | --- |
| Preorder | Root, left, right | U, S, R, T, V, W, X, Y, Z |
| Inorder | Left, root, right | R, S, T, U, V, X, Z, Y, W |
| Postorder | Left, right, root | R, T, S, Z, Y, X, W, V, U |

<!-- pagebreak -->

## Question 4 · Graph traversals

Figure 3 is captioned “Undirected Graph,” but its edges have arrowheads. Following the *Graph Exploration* lecture notes (slides 9 and 29), treat the arrows as one-way edges. When several neighbours are available, choose them alphabetically.

### (a) Directed adjacency matrix

Rows are sources and columns are destinations. Enter 1 for each outgoing edge and 0 otherwise. For example, H → G makes the H–G entry 1, while the G–H entry is 0.

```text
    A B C D E F G H I
A   0 1 0 0 0 0 0 0 0
B   0 0 1 0 0 0 0 0 0
C   0 0 0 1 1 1 0 0 0
D   0 0 0 0 0 0 1 0 0
E   0 0 0 0 0 0 0 1 1
F   0 0 0 0 0 0 0 0 0
G   0 0 0 0 0 0 0 0 0
H   0 0 0 1 0 0 1 0 1
I   0 0 0 0 0 0 0 0 0
```

### (b) Iterative DFS and BFS from A

The red numbers show when each vertex is first visited. Use alphabetical order to choose among outgoing neighbours.

<div class="traversals">
<div class="traversal">
<h4>DFS · stack</h4>
<p>Mark a vertex when you push it. Pop when the top has no unvisited neighbour.</p>
<svg viewBox="0 0 195 175" role="img" aria-label="DFS directed graph with numbered visit order"><defs><marker id="dfs-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#53697a"/></marker></defs><line x1="77.0" y1="28.0" x2="77.0" y2="41.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="77.0" y1="62.0" x2="77.0" y2="75.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="67.0" y1="86.0" x2="41.0" y2="86.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="87.0" y1="86.0" x2="113.0" y2="86.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="77.0" y1="96.0" x2="77.0" y2="112.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="124.0" y1="96.0" x2="124.0" y2="112.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="131.9" y1="92.2" x2="162.4" y2="116.2" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="114.0" y1="123.0" x2="88.0" y2="123.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="134.0" y1="123.0" x2="160.0" y2="123.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="124.0" y1="133.0" x2="124.0" y2="149.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><line x1="84.9" y1="129.2" x2="115.4" y2="153.2" stroke="#53697a" stroke-width="1.15" marker-end="url(#dfs-arrow)"/><circle cx="77" cy="18" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="21.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">A</text><text x="88" y="11" fill="#9e3624" font-size="10" font-weight="bold">1</text><circle cx="77" cy="52" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="55.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">B</text><text x="88" y="45" fill="#9e3624" font-size="10" font-weight="bold">2</text><circle cx="77" cy="86" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="89.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">C</text><text x="88" y="79" fill="#9e3624" font-size="10" font-weight="bold">3</text><circle cx="77" cy="123" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="126.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">D</text><text x="88" y="116" fill="#9e3624" font-size="10" font-weight="bold">4</text><circle cx="124" cy="86" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="124" y="89.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">E</text><text x="135" y="79" fill="#9e3624" font-size="10" font-weight="bold">6</text><circle cx="30" cy="86" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="30" y="89.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">F</text><text x="41" y="79" fill="#9e3624" font-size="10" font-weight="bold">9</text><circle cx="124" cy="160" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="124" y="163.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">G</text><text x="135" y="153" fill="#9e3624" font-size="10" font-weight="bold">5</text><circle cx="124" cy="123" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="124" y="126.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">H</text><text x="135" y="116" fill="#9e3624" font-size="10" font-weight="bold">7</text><circle cx="171" cy="123" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="171" y="126.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">I</text><text x="182" y="116" fill="#9e3624" font-size="10" font-weight="bold">8</text></svg>
<table class="trace"><thead><tr><th>Action</th><th>Stack · bottom to top</th></tr></thead><tbody><tr><td>Push A</td><td><span class="cells"><span>A</span></span></td></tr><tr><td>Push B</td><td><span class="cells"><span>A</span><span>B</span></span></td></tr><tr><td>Push C</td><td><span class="cells"><span>A</span><span>B</span><span>C</span></span></td></tr><tr><td>Push D</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>D</span></span></td></tr><tr><td>Push G</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>D</span><span>G</span></span></td></tr><tr><td>Pop G</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>D</span></span></td></tr><tr><td>Pop D</td><td><span class="cells"><span>A</span><span>B</span><span>C</span></span></td></tr><tr><td>Push E</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>E</span></span></td></tr><tr><td>Push H</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>E</span><span>H</span></span></td></tr><tr><td>Push I</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>E</span><span>H</span><span>I</span></span></td></tr><tr><td>Pop I</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>E</span><span>H</span></span></td></tr><tr><td>Pop H</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>E</span></span></td></tr><tr><td>Pop E</td><td><span class="cells"><span>A</span><span>B</span><span>C</span></span></td></tr><tr><td>Push F</td><td><span class="cells"><span>A</span><span>B</span><span>C</span><span>F</span></span></td></tr><tr><td>Pop F</td><td><span class="cells"><span>A</span><span>B</span><span>C</span></span></td></tr><tr><td>Pop C</td><td><span class="cells"><span>A</span><span>B</span></span></td></tr><tr><td>Pop B</td><td><span class="cells"><span>A</span></span></td></tr><tr><td>Pop A</td><td>∅</td></tr></tbody></table>
<p><strong>Order</strong> A → B → C → D → G → E → H → I → F</p>
</div>
<div class="traversal">
<h4>BFS · queue</h4>
<p>Mark a vertex when you put it at the rear. Remove from the front and add its unvisited neighbours.</p>
<svg viewBox="0 0 195 175" role="img" aria-label="BFS directed graph with numbered visit order"><defs><marker id="bfs-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#53697a"/></marker></defs><line x1="77.0" y1="28.0" x2="77.0" y2="41.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="77.0" y1="62.0" x2="77.0" y2="75.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="67.0" y1="86.0" x2="41.0" y2="86.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="87.0" y1="86.0" x2="113.0" y2="86.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="77.0" y1="96.0" x2="77.0" y2="112.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="124.0" y1="96.0" x2="124.0" y2="112.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="131.9" y1="92.2" x2="162.4" y2="116.2" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="114.0" y1="123.0" x2="88.0" y2="123.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="134.0" y1="123.0" x2="160.0" y2="123.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="124.0" y1="133.0" x2="124.0" y2="149.0" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><line x1="84.9" y1="129.2" x2="115.4" y2="153.2" stroke="#53697a" stroke-width="1.15" marker-end="url(#bfs-arrow)"/><circle cx="77" cy="18" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="21.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">A</text><text x="88" y="11" fill="#9e3624" font-size="10" font-weight="bold">1</text><circle cx="77" cy="52" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="55.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">B</text><text x="88" y="45" fill="#9e3624" font-size="10" font-weight="bold">2</text><circle cx="77" cy="86" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="89.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">C</text><text x="88" y="79" fill="#9e3624" font-size="10" font-weight="bold">3</text><circle cx="77" cy="123" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="77" y="126.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">D</text><text x="88" y="116" fill="#9e3624" font-size="10" font-weight="bold">4</text><circle cx="124" cy="86" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="124" y="89.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">E</text><text x="135" y="79" fill="#9e3624" font-size="10" font-weight="bold">5</text><circle cx="30" cy="86" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="30" y="89.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">F</text><text x="41" y="79" fill="#9e3624" font-size="10" font-weight="bold">6</text><circle cx="124" cy="160" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="124" y="163.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">G</text><text x="135" y="153" fill="#9e3624" font-size="10" font-weight="bold">7</text><circle cx="124" cy="123" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="124" y="126.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">H</text><text x="135" y="116" fill="#9e3624" font-size="10" font-weight="bold">8</text><circle cx="171" cy="123" r="10" fill="#f7f9fc" stroke="#173d57"/><text x="171" y="126.4" text-anchor="middle" fill="#173d57" font-size="9.5" font-weight="bold">I</text><text x="182" y="116" fill="#9e3624" font-size="10" font-weight="bold">9</text></svg>
<table class="trace"><thead><tr><th>Action</th><th>Add</th><th>Queue · front to rear</th></tr></thead><tbody><tr><td>Start A</td><td>A</td><td><span class="cells"><span>A</span></span></td></tr><tr><td>Remove A</td><td>B</td><td><span class="cells"><span>B</span></span></td></tr><tr><td>Remove B</td><td>C</td><td><span class="cells"><span>C</span></span></td></tr><tr><td>Remove C</td><td>D E F</td><td><span class="cells"><span>D</span><span>E</span><span>F</span></span></td></tr><tr><td>Remove D</td><td>G</td><td><span class="cells"><span>E</span><span>F</span><span>G</span></span></td></tr><tr><td>Remove E</td><td>H I</td><td><span class="cells"><span>F</span><span>G</span><span>H</span><span>I</span></span></td></tr><tr><td>Remove F</td><td>—</td><td><span class="cells"><span>G</span><span>H</span><span>I</span></span></td></tr><tr><td>Remove G</td><td>—</td><td><span class="cells"><span>H</span><span>I</span></span></td></tr><tr><td>Remove H</td><td>—</td><td><span class="cells"><span>I</span></span></td></tr><tr><td>Remove I</td><td>—</td><td>∅</td></tr></tbody></table>
<p><strong>Order</strong> A → B → C → D → E → F → G → H → I</p>
</div>
</div>

**If following the caption.** Enter both directions for each edge. DFS becomes A → B → C → D → G → H → E → I → F. The BFS order stays the same.

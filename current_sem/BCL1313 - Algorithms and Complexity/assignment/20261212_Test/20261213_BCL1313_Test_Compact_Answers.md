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

**DFS (slide 40).** Push A and mark it visited. From the top of the stack, push and mark the first unvisited outgoing neighbour. Pop when no unvisited outgoing neighbour remains.

```text
Push A, B, C, D, G  ->  [A B C D G]
Pop G, D            ->  [A B C]
Push E, H, I        ->  [A B C E H I]
Pop I, H, E         ->  [A B C]
Push F              ->  [A B C F]
Pop F, C, B, A      ->  []
```

**DFS order** · A, B, C, D, G, E, H, I, F

**BFS (slide 42).** Enqueue and mark A. Remove vertices from the front, then mark and enqueue each unvisited outgoing neighbour at the rear.

```text
Removed     Start  A    B    C       D       E         F      G    H   I
Queue       [A]    [B]  [C]  [D E F] [E F G] [F G H I] [G H I] [H I] [I] []
```

**BFS order** · A, B, C, D, E, F, G, H, I

**If following the caption.** Add the reverse of every edge to make the matrix symmetric. DFS then visits A, B, C, D, G, H, E, I, F. The BFS order stays the same, with H first enqueued from D.

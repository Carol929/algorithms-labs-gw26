---
layout: default
title: Lab 11
nav_order: 12
---

# CSCI 3212 Lab 11: Dynamic Programming and Maximum Flow

Dynamic programming saves answers to smaller problems so we can reuse them.
This week, we will build tables for two problems, then work backward through
those tables to recover the choices that produced an optimal answer. We will
also cover maximum flow from the November 12 lecture.

1. **Part 1: 0/1 Knapsack:** Choose items that give the highest value within a weight limit.
2. **Part 2: Longest Common Subsequence:** Find a longest sequence shared by two strings.
3. **Part 3: Maximum Flow:** Send as much as possible through a network of limited edges.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Short traces and analysis questions |
| `dynamic_programming.py` | Four implementation TODOs (Parts 1 and 2) |
| `network_flow.py` | One implementation TODO (Part 3) |
| `lab_checks.py` | Provided checks |

- [ ] Build the knapsack table and recover the selected items.
- [ ] Build the LCS table and recover a common subsequence.
- [ ] Find a maximum flow and the matching minimum cut.

### From recursion to a table

A recursive solution can ask the same question many times. For example,
computing `F(5)` and `F(4)` recursively both requires `F(3)`.
**Memoization** saves a recursive call's answer for later calls.
**Tabulation** fills answers in an order that makes each dependency available
before it is needed. We will use tabulation here.

For each problem, identify the **state** (what one cell means), the
**recurrence** (how smaller answers produce it), the **base cases**, and
the **fill order**. The optimization problems below have optimal substructure:
once we fix a choice, we can use an optimal answer to the smaller problem
that remains. Their subproblems also overlap, so saving those answers helps.

---

## Part 1: 0/1 Knapsack

### Background: Take it or leave it

Each item has a weight and a value. Choose a subset whose total weight is
at most capacity `W`, maximizing total value. Each item can be used once.
Items with identical weights and values are still separate items.

The lecture example has capacity `10`:

| Item | Weight | Value |
|---|---|---|
| 1 | 6 | 30 |
| 2 | 5 | 20 |
| 3 | 5 | 20 |

Choosing the highest value-to-weight ratio first takes item 1 and leaves
four units of unused capacity. A DP table lets us compare all valid
combinations without listing every subset.

Define `dp[i][w]` as the best value using the **first `i` items** with a
capacity limit of `w`. Row zero and column zero contain zero: having no
items or no capacity gives no value.

For item `i`, we can skip it and keep `dp[i-1][w]`. If it fits, we can take
it and add its value to `dp[i-1][w-weight]`. Both choices use the previous
row, which keeps us from taking the same item again.

In Python, item `i` is at index `i-1`. Thus `weights[i-1]` and
`values[i-1]` describe the item considered in row `i`.

### Pseudocode: Build the table

```text
KNAPSACK-TABLE(weights, values, W)
  n = number of items
  dp = (n+1) by (W+1) table of zeros
  for i = 1 to n
    weight = weights[i-1]
    value = values[i-1]
    for w = 1 to W
      dp[i][w] = dp[i-1][w]
      if weight <= w
        dp[i][w] = max(dp[i][w], value + dp[i-1][w-weight])
  return dp
```

For example, `dp[2][6]` compares skipping item 2 (value 30) with taking
it (`20 + dp[1][1] = 20`). The cell stays 30.

### 1.1 Short trace

**TODO 1.1:** Use the lecture example. For each cell, show the value for
skipping the item, the value for taking it, and the resulting cell value.

| Cell | Skip | Take | Result |
|---|---|---|---|
| `dp[2][5]` | `dp[1][5] = 0` | `20 + dp[1][0] = 20` | 20 |
| `dp[2][10]` | `dp[1][10] = 30` | `20 + dp[1][5] = 20` | 30 |
| `dp[3][10]` | `dp[2][10] = 30` | `20 + dp[2][5] = 40` | 40 |

Which items produce the final answer? Give their total weight and value.

The final answer uses items 2 and 3 (zero-based indices 1 and 2). Their total weight is 10 and their total value is 40. The greedy choice of item 1 only reaches 30.

### Recover the selected items

Start at `dp[n][W]`. If the value equals the cell directly above it, skip
that item. Otherwise, record the item and subtract its weight from the
remaining capacity. Move up one row either way. On a tie, we always skip
the current item so the result is predictable.

```text
KNAPSACK-ITEMS(dp, weights, W)
  chosen = empty list
  w = W
  for i = number of items down to 1
    if dp[i][w] != dp[i-1][w]
      append i-1 to chosen
      w = w - weights[i-1]
  reverse chosen
  return chosen
```

### 1.2 Implementation and analysis

**TODO 1.2A:** Complete `knapsack_table`. Assume positive integer weights,
nonnegative integer values, equal list lengths, and an integer capacity
`W >= 0`. Return the whole table, including its base row and column.

**TODO 1.2B:** Complete `knapsack_items`. It receives the completed table
and returns the selected **zero-based item indices** in increasing order.
Keep all inputs unchanged.

**TODO 1.3:** Answer each question.

1.  Derive the time and space bounds for building the table in terms of `n`
    and `W`. Give the traceback time separately.

    The table has (n+1)(W+1) cells. Each cell does constant work (one comparison and at most one addition), so building it takes Θ(nW) time and Θ(nW) space. The traceback moves up one row per step and does constant work each time, so it takes O(n) time.

2.  A positive capacity stored in `b` binary bits can be as large as
    `2^b - 1`. Why is the table algorithm called *pseudo-polynomial*? What
    happens to its number of columns as `b` grows?

    The running time Θ(nW) is polynomial in the numeric value of W, but not in the size of the input. Writing W only takes b bits, and W can be as large as 2^b - 1. So the table can have about 2^b columns, and the number of columns doubles each time b grows by one bit. The work is exponential in the input length, which is why the algorithm is called pseudo-polynomial.

3.  Memoization would instead start at `dp[n][W]` and save only the cells
    that the recursion reaches. Give one advantage of each approach.

    Memoization computes only the cells the recursion actually reaches. When the weights are large or few capacities are reachable, that can be far fewer than nW cells. Tabulation avoids recursion overhead and deep call stacks, and its fixed fill order is simple and predictable (it also makes row-by-row space savings easy).

---

## Part 2: Longest Common Subsequence

### Background: Keep the order

A subsequence keeps characters in their original order and may skip
characters. For example, `AC` is a subsequence of `ABC`. A longest common
subsequence (LCS) is a longest sequence that appears in both input strings.
There can be several valid answers of the same length.

Define `c[i][j]` as the LCS length for the first `i` characters of `x` and
the first `j` characters of `y`. Empty prefixes give a base row and column
of zeros.

If `x[i-1] == y[j-1]`, extend the answer for the two shorter prefixes:
`c[i][j] = c[i-1][j-1] + 1`. Otherwise, compare dropping the last character
of either prefix: `max(c[i-1][j], c[i][j-1])`.

Fill rows from top to bottom, and each row from left to right. The cells
above, left, and diagonally above-left are then ready when needed.

### Pseudocode

```text
LCS-TABLE(x, y)
  c = (length(x)+1) by (length(y)+1) table of zeros
  for i = 1 to length(x)
    for j = 1 to length(y)
      if x[i-1] = y[j-1]
        c[i][j] = c[i-1][j-1] + 1
      else
        c[i][j] = max(c[i-1][j], c[i][j-1])
  return c

LCS-SEQUENCE(c, x, y)
  i = length(x), j = length(y)
  letters = empty list
  while i > 0 and j > 0
    if x[i-1] = y[j-1]
      append x[i-1] to letters
      i = i-1, j = j-1
    else if c[i-1][j] >= c[i][j-1]
      i = i-1
    else
      j = j-1
  reverse letters
  return letters joined into a string
```

Traceback starts at the bottom-right cell. Matching characters contribute
to the answer and move us diagonally. At a mismatch, follow the larger
neighbor; on a tie, move **up**. Characters are collected backward, so
reverse them before joining.

### 2.1 Short trace

Use the lecture's `x = "ABCB"` and `y = "BDCAB"`. The completed table is
provided so you can focus on the traceback.

| Prefix of `x` | Empty | B | BD | BDC | BDCA | BDCAB |
|---|---|---|---|---|---|---|
| Empty | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 0 | 0 | 1 | 1 |
| AB | 0 | 1 | 1 | 1 | 1 | 2 |
| ABC | 0 | 1 | 1 | 2 | 2 | 2 |
| ABCB | 0 | 1 | 1 | 2 | 2 | 3 |

**TODO 2.1:** Starting at `(4, 5)`, list each visited `(i, j)`, the move
made, and any character recorded. Stop when either index reaches zero.
Give the final subsequence. Explain the move from `(3, 4)` using the two
neighboring values.

| Visited `(i, j)` | Compare | Move | Recorded |
|---|---|---|---|
| (4, 5) | `B = B` match | diagonal to (3, 4) | B |
| (3, 4) | `C ≠ A`, up `c[2][4] = 1`, left `c[3][3] = 2` | left to (3, 3) | none |
| (3, 3) | `C = C` match | diagonal to (2, 2) | C |
| (2, 2) | `B ≠ D`, up `c[1][2] = 0`, left `c[2][1] = 1` | left to (2, 1) | none |
| (2, 1) | `B = B` match | diagonal to (1, 0) | B |
| (1, 0) | `j = 0` | stop | none |

The letters were collected as B, C, B. Reversing gives the final subsequence BCB, which has length 3 and matches c[4][5] = 3.

At (3, 4), x[2] = C and y[3] = A do not match. The cell above, c[2][4], is 1 and the cell to the left, c[3][3], is 2. The left neighbor is larger, so dropping the last character of y keeps the longer answer. We move left to (3, 3). This is not a tie, so the tie rule does not apply.

### 2.2 Implementation and analysis

**TODO 2.2A:** Complete `lcs_table`, returning the full length table.

**TODO 2.2B:** Complete `lcs_sequence`, returning one LCS string using the
specified tie rule. It receives the table returned by `lcs_table`.
Empty input strings are valid and have an empty LCS. Keep inputs unchanged.

**TODO 2.3:** Answer each question.

1.  For strings of lengths `m` and `n`, derive the table's time and space
    bounds and the traceback time.

    The table has (m+1)(n+1) cells and each takes constant time, so building it takes Θ(mn) time and Θ(mn) space. Each traceback step decreases i, j, or both, so it takes at most m + n steps, which is O(m + n) time.

2.  If we only needed the length, which rows would we need to keep while
    computing a new row?

    Row i only reads row i-1 (the cells above and above-left) and earlier cells in row i (the cell to the left). So we only need to keep the previous row and the current row. That cuts the space to O(n), or O(min(m, n)) if we put the shorter string along the columns.

---

## Part 3: Maximum Flow

### Background: Push flow, then allow undo

A flow network is a directed graph with a **source** `s`, a **sink** `t`,
and a nonnegative capacity on each edge. A flow sends some amount along each
edge, never more than its capacity. Every vertex except `s` and `t` must
pass on exactly what it receives. We want the largest total flow from `s`
to `t`.

The **residual graph** shows what we can still change. If edge `u -> v` has
capacity `c` and carries flow `f`, it has `c - f` left going forward. It
also gets a backward edge `v -> u` with capacity `f`, which lets a later
path cancel flow that an earlier path sent.

An **augmenting path** goes from `s` to `t` using only residual edges with
positive capacity. Its **bottleneck** is the smallest of those capacities.
Ford–Fulkerson keeps finding such a path and pushing its bottleneck.
**Edmonds–Karp** finds each path with BFS, so every path it uses has the
fewest possible edges.

A **cut** splits the vertices into `S`, which contains `s`, and `T`, which
contains `t`. Its capacity adds the capacities of edges from `S` to `T`
only. Every flow is at most every cut's capacity. The
**max-flow min-cut theorem** says the largest flow equals the smallest cut.
When BFS can no longer reach `t`, the vertices it did reach form a smallest
cut.

### Pseudocode

The code stores capacities in an `n` by `n` matrix: `capacity[u][v]` is the
capacity of `u -> v`, and 0 means no edge. The provided `bfs_path` checks
neighbors in increasing index order. It returns a `parent` list when it
reaches `t`, or `None` otherwise.

```text
EDMONDS-KARP(capacity, s, t)
  residual = copy of capacity
  total = 0
  parent = BFS-PATH(residual, s, t)
  while parent is not None
    path = edges found by following parent from t back to s
    b = smallest residual[u][v] over edges (u, v) in path
    for each edge (u, v) in path
      residual[u][v] = residual[u][v] - b
      residual[v][u] = residual[v][u] + b
    total = total + b
    parent = BFS-PATH(residual, s, t)
  flow[u][v] = max(0, capacity[u][v] - residual[u][v]) for every u, v
  return total, flow
```

The last step turns leftover capacity back into flow. Taking `max(0, ...)`
drops entries that only came from backward edges.

### 3.1 Short trace

Use the lecture network with `s = 0`, `A = 1`, `B = 2`, and `t = 3`:

| Edge | `s -> A` | `s -> B` | `A -> B` | `A -> t` | `B -> t` |
|---|---|---|---|---|---|
| Capacity | 10 | 8 | 5 | 7 | 10 |

**TODO 3.1:** Trace Edmonds–Karp. The first round is done for you.

| Round | Path | Bottleneck | Total flow |
|---|---|---|---|
| 1 | `s -> A -> t` | 7 | 7 |
| 2 | `s -> B -> t` | 8 | 15 |
| 3 | `s -> A -> B -> t` | 2 | 17 |

After round 3, BFS cannot reach `t`. Which vertices can it reach? Use them
as `S`. List the edges from `S` to `T` and add their capacities. How does
this compare with the total flow?

After round 3, BFS from s reaches A (through s -> A, residual 1) and then B (through A -> B, residual 3). Both A -> t and B -> t have residual 0, so it cannot reach t. So S = {s, A, B} and T = {t}.

The edges from S to T are A -> t (7) and B -> t (10). The cut capacity is 17, which equals the total flow of 17. By the max-flow min-cut theorem, this proves the flow is maximum and the cut is minimum.

### 3.2 Implementation and analysis

**TODO 3.2:** Complete `edmonds_karp` in `network_flow.py`. Assume a square
matrix of nonnegative integers and `s != t`. Return the total flow and the
flow matrix. Keep `capacity` unchanged.

**TODO 3.3:** Answer each question.

1.  Why do we add `b` to `residual[v][u]`? What can go wrong without
    backward edges?

    Adding b to residual[v][u] records that b units now travel along u -> v and could be sent back. A later path can use that backward edge to cancel some of the flow and send it a different way. Without backward edges, an early bad path can never be undone, so the algorithm can get stuck below the maximum. For example, if every edge in the diamond network has capacity 1 and the first path is s -> A -> B -> t, it blocks both A -> t and s -> B from being useful. The algorithm stops at a flow of 1, even though the maximum is 2 (s -> A -> t and s -> B -> t). With the backward edge, the path s -> B -> A -> t fixes this.

2.  Consider the diamond network with `s -> A`, `s -> B`, `A -> t`, and
    `B -> t`, each with capacity `C`, plus `A -> B` with capacity 1. How
    many rounds does Edmonds–Karp take? Why could a version that picks *any*
    augmenting path take `2C` rounds?

    Edmonds–Karp takes 2 rounds. BFS always finds a shortest path, so it uses s -> A -> t (bottleneck C) and then s -> B -> t (bottleneck C). Both edges out of s are then full, so the next BFS cannot reach t. A version that picks any augmenting path could keep choosing the three-edge paths through the middle edge. It could alternate between s -> A -> B -> t and s -> B -> A -> t, where the second uses the backward edge B -> A. Each of these paths has bottleneck 1, so each round adds only 1 to the flow. Reaching the maximum of 2C would then take 2C rounds, which grows with the capacities rather than the size of the graph.

3.  Edmonds–Karp performs `O(VE)` rounds, and each call to `bfs_path` may
    scan the whole matrix. Give the total running time.

    There are O(VE) rounds. Each call to bfs_path on a V by V matrix checks every entry of each row it visits, so it takes O(V^2) time. Updating the path costs only O(V). The total running time is O(VE · V^2) = O(V^3 E). Since E = O(V^2), this is also O(V^5).

---

## Check your implementations

From the `lab11` folder, run:

```bash
python3 dynamic_programming.py
python3 network_flow.py
```

The supplied checks cover the lecture examples, empty inputs, ties, and
items that cannot fit. The flow checks compare your total with the smallest
cut found by trying every split, then check each edge's capacity and that
each vertex passes on what it receives. Unfinished functions report
`[TODO]`. Complete the five implementations and the written answers.

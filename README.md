# Compiler Design Lab Practicals (Python Implementation)

A comprehensive, modular, and educational implementation of all fundamental **Compiler Design Syntax Analysis (Parsing)** practicals written in Python. This repository translates traditional C-based compiler practicals into clear, idiomatic, and readable Python code with step-by-step visualizations.

---

## 📚 Table of Contents
1. [Overview](#overview)
2. [Hierarchy of Parsers](#hierarchy-of-parsers)
3. [Practicals Index](#practicals-index)
4. [Detailed Practical Descriptions](#detailed-practical-descriptions)
   - [Practical 1: FIRST and FOLLOW Set Computation](#practical-1-first-and-follow-set-computation)
   - [Practical 2: LL(1) Predictive Parser](#practical-2-ll1-predictive-parser)
   - [Practical 3–5: LR(0) Parser Suite](#practical-35-lr0-parser-suite)
   - [Practical 6–8: SLR(1) Parser Suite](#practical-68-slr1-parser-suite)
   - [Practical 9–11: CLR(1) Parser Suite](#practical-911-clr1-parser-suite)
   - [Practical 12–14: LALR(1) Parser Suite](#practical-1214-lalr1-parser-suite)
5. [Grammar Format & Conventions](#grammar-format--conventions)
6. [How to Run](#how-to-run)
7. [Dependencies & Requirements](#dependencies--requirements)

---

## 🔍 Overview
Syntax Analysis (Parsing) is the second phase of a compiler. It checks whether a sequence of tokens adheres to the syntactic specification defined by a Context-Free Grammar (CFG).

This suite covers:
- **Top-Down Parsing:** Recursive-descent predictive parsing, table-driven LL(1) parsing, and backtracking.
- **Operator-Precedence Parsing:** Terminal precedence relations and shift-reduce parsing.
- **Bottom-Up Parsing (Shift-Reduce):**
  - **LR(0):** Canonical collection of items without lookahead.
  - **SLR(1):** Simple LR using $FOLLOW$ sets to reduce conflicts.
  - **CLR(1):** Canonical LR with lookaheads $[A \to \alpha \cdot \beta, a]$.
  - **LALR(1):** Look-Ahead LR merging identical core states for space efficiency.

---

## 📊 Hierarchy of Parsers

```
                ┌─────────────────────────────┐
                │        LR(1) / CLR(1)       │ (Most Powerful, Largest States)
                └──────────────┬──────────────┘
                               │ Merges core states
                ┌──────────────▼──────────────┐
                │           LALR(1)           │ (Yacc / Bison / Modern Compilers)
                └──────────────┬──────────────┘
                               │ Restricts reduction to FOLLOW(A)
                ┌──────────────▼──────────────┐
                │           SLR(1)            │
                └──────────────┬──────────────┘
                               │ No lookahead on reduction
                ┌──────────────▼──────────────┐
                │            LR(0)            │ (Weakest Bottom-Up Parser)
                └─────────────────────────────┘
```

---

## 🗂 Practicals Index

| Folder / Module | Category | Purpose |
|---|---|---|
| `top_down/` | Top-down analysis and parsing | FIRST/FOLLOW, recursive descent, table-driven LL(1), and backtracking. |
| `bottom_up/operator_precedence/` | Bottom-up parser | Arithmetic operator-precedence shift-reduce parser. |
| `bottom_up/lr0/` | Bottom-up parser | LR(0) item/conflict analysis, ACTION/GOTO table, and input tester. |
| `bottom_up/slr1/` | Bottom-up parser | SLR(1) conflict analysis, parsing table, and input tester. |
| `bottom_up/clr1/` | Bottom-up parser | Canonical LR(1) items, parsing table, and input tester. |
| `bottom_up/lalr1/` | Bottom-up parser | LALR(1) state merging, parsing table, and input tester. |

Each LR-family folder contains a `*_simple.py` analysis script, a `*_parser.py`
table generator, and a `*_input_string_check.py` interactive tester.

---

## 📖 Detailed Practical Descriptions

### Practical 1: FIRST and FOLLOW Set Computation
- **File:** `top_down/first_follow.py`
- **Algorithm:**
  - $FIRST(\alpha)$: Set of terminals that begin strings derived from $\alpha$.
  - $FOLLOW(A)$: Set of terminals that can appear immediately to the right of non-terminal $A$.
- **Sample Run:**
  ```bash
  python -m top_down.first_follow
  ```
- **Output:**
  ```text
  FIRST(E)  = { (, i }
  FIRST(X)  = { #, + }
  FOLLOW(E) = { $, ) }
  FOLLOW(T) = { $, ), + }
  ```

---

### Practical 2: LL(1) Predictive Parser
- **File:** `top_down/ll1_parser.py`
- **Concept:** Constructs table $M[A, a]$ where for production $A \to \alpha$:
  - Add $A \to \alpha$ to $M[A, a]$ for all $a \in FIRST(\alpha)$.
  - If $\epsilon \in FIRST(\alpha)$, add $A \to \alpha$ to $M[A, b]$ for all $b \in FOLLOW(A)$.
- **Parsing:** Uses an explicit stack initialized to `['$', 'S']`. Matches terminals or expands non-terminals.

### Additional Parsing Practicals
- **`top_down/recursive_descent_parser.py`:** Uses the same default LL(1) arithmetic grammar as the LL(1) parser, but selects productions while recursively calling a function for each non-terminal. It rejects grammars with LL(1) selection conflicts.
- **`top_down/backtracking_parser.py`:** Tries alternatives in order and returns to an earlier choice when a branch fails. Its default grammar is `S->aSb|#`; left-recursive cycles at the same input position are skipped, so provide a non-left-recursive grammar.
- **`bottom_up/operator_precedence/operator_precedence_parser.py`:** Builds terminal precedence relations and uses a shift-reduce stack for expressions with operand `i`, operators `+`, `-`, `*`, `/`, and parentheses. `*` and `/` bind more tightly than `+` and `-`; operators at the same level are left-associative.

---

### Practical 3–5: LR(0) Parser Suite
- **Folder:** `bottom_up/lr0/` (`lr0_simple.py`, `lr0_parser.py`, `lr0_input_string_check.py`)
- **Concept:**
  - Augments grammar with $S' \to S$.
  - Generates items $A \to \alpha \cdot \beta$ using `CLOSURE` and `GOTO`.
  - Places reduction $r_i$ across **all terminals** in $ACTION[i, \cdot]$.
  - Identifies **Shift-Reduce (SR)** and **Reduce-Reduce (RR)** conflicts.

---

### Practical 6–8: SLR(1) Parser Suite
- **Folder:** `bottom_up/slr1/` (`slr1_simple.py`, `slr1_parser.py`, `slr1_input_string_check.py`)
- **Concept:**
  - Refines LR(0) by placing reduction $A \to \alpha$ **only in $FOLLOW(A)$**.
  - Eliminates many spurious Shift-Reduce conflicts present in pure LR(0).

---

### Practical 9–11: CLR(1) Parser Suite
- **Folder:** `bottom_up/clr1/` (`clr1_simple.py`, `clr1_parser.py`, `clr1_input_string_check.py`)
- **Concept:**
  - Carries a lookahead terminal with every item: $[A \to \alpha \cdot \beta, a]$.
  - Reduces $A \to \alpha$ on terminal $a$ only when $a$ equals the lookahead.
  - Prevents conflicts by splitting states that have different context lookaheads.

---

### Practical 12–14: LALR(1) Parser Suite
- **Folder:** `bottom_up/lalr1/` (`lalr1_simple.py`, `lalr1_parser.py`, `lalr1_input_string_check.py`)
- **Concept:**
  - Detects states in the CLR(1) automaton having identical cores $(A \to \alpha \cdot \beta)$.
  - Merges these states by taking the union of their lookaheads.
  - Produces an automaton with the exact same number of states as LR(0), but with the lookahead precision of LR(1).

---

## 📝 Grammar Format & Conventions

- **Non-Terminals:** Uppercase letters (`E`, `T`, `F`, `S`, `C`, `A`, `B`).
- **Terminals:** Lowercase letters or symbols (`+`, `*`, `(`, `)`, `i`, `a`, `b`, `c`, `d`).
- **Epsilon (Null):** Represented by `#` or `ε`.
- **End of Input Marker:** Represented by `$`.
- **Production Syntax:**
  ```text
  E->TX
  X->+TX|#
  T->FY
  Y->*FY|#
  F->(E)|i
  ```
- *Grammar-driven scripts provide interactive defaults and accept custom grammars. The operator-precedence script uses its documented arithmetic-expression grammar.*

---

## 🚀 How to Run

Run commands from the repository root with standard Python 3. Use module form
(`python -m ...`) so imports between the categorized packages resolve correctly:

```bash
# Top-down
python -m top_down.first_follow
python -m top_down.ll1_parser
python -m top_down.recursive_descent_parser
python -m top_down.backtracking_parser

# Operator precedence
python -m bottom_up.operator_precedence.operator_precedence_parser

# LR(0)
python -m bottom_up.lr0.lr0_simple
python -m bottom_up.lr0.lr0_parser
python -m bottom_up.lr0.lr0_input_string_check

# SLR(1)
python -m bottom_up.slr1.slr1_simple
python -m bottom_up.slr1.slr1_parser
python -m bottom_up.slr1.slr1_input_string_check

# CLR(1)
python -m bottom_up.clr1.clr1_simple
python -m bottom_up.clr1.clr1_parser
python -m bottom_up.clr1.clr1_input_string_check

# LALR(1)
python -m bottom_up.lalr1.lalr1_simple
python -m bottom_up.lalr1.lalr1_parser
python -m bottom_up.lalr1.lalr1_input_string_check
```

---

## ⚙️ Dependencies & Requirements
- **Python Version:** Python 3.8+ (tested on Python 3.10)
- **External Libraries:** **None!** (Pure standard library: `sys`, `collections`, `re`).


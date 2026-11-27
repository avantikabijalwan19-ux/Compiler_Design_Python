"""
Practical: Recursive-Descent Predictive Parser
Description:
    Parses an LL(1) grammar with one recursive function per non-terminal.
    Unlike ll1_parser.py, production selection happens during recursive calls
    rather than by repeatedly consulting an explicit parsing stack.
"""

from top_down.first_follow import (
    compute_first,
    compute_follow,
    compute_first_of_string,
)


def parse_grammar(lines):
    productions = {}
    non_terminals = []
    terminals = set()

    for line in lines:
        line = line.strip().replace(" ", "").replace("ε", "#")
        if not line or "->" not in line:
            continue
        lhs, rhs_part = line.split("->", 1)
        if not lhs or not lhs.isupper() or len(lhs) != 1:
            raise ValueError("Use a single uppercase letter for each non-terminal.")
        if lhs not in productions:
            non_terminals.append(lhs)
            productions[lhs] = []
        for rhs in rhs_part.split("|"):
            productions[lhs].append(rhs)

    if not non_terminals:
        raise ValueError("Enter at least one production.")

    for rhs_list in productions.values():
        for rhs in rhs_list:
            for symbol in rhs:
                if symbol.isupper() and symbol not in productions:
                    raise ValueError(f"Non-terminal {symbol} has no production.")
                if symbol != "#" and not symbol.isupper():
                    terminals.add(symbol)

    return productions, non_terminals, terminals


def build_selection_map(productions, non_terminals, terminals, first, follow):
    selection = {nt: {} for nt in non_terminals}
    conflicts = []

    for nt, rhs_list in productions.items():
        for rhs in rhs_list:
            first_rhs = compute_first_of_string(rhs, first, terminals)
            lookaheads = first_rhs - {"#"}
            if "#" in first_rhs:
                lookaheads.update(follow[nt])
            for lookahead in lookaheads:
                if lookahead in selection[nt]:
                    conflicts.append((nt, lookahead, selection[nt][lookahead], rhs))
                else:
                    selection[nt][lookahead] = rhs

    return selection, conflicts


def parse_input(input_string, start_symbol, productions, non_terminals,
                terminals, first, follow):
    selection, conflicts = build_selection_map(
        productions, non_terminals, terminals, first, follow
    )
    if conflicts:
        print("Grammar is not LL(1); recursive production selection is ambiguous:")
        for nt, lookahead, first_rhs, second_rhs in conflicts:
            print(f"  {nt} on '{lookahead}': {first_rhs} or {second_rhs}")
        return False

    tokens = list(input_string)
    if "$" in tokens:
        if tokens[-1] != "$":
            print("Error: '$' is only valid at the end of the input.")
            return False
        tokens.pop()
    if any(token not in terminals for token in tokens):
        print("Error: input contains a symbol not used as a grammar terminal.")
        return False

    position = 0
    trace = []

    def parse_non_terminal(nt):
        nonlocal position
        lookahead = tokens[position] if position < len(tokens) else "$"
        rhs = selection[nt].get(lookahead)
        if rhs is None:
            trace.append(f"Error: no production for {nt} on '{lookahead}'")
            return False

        trace.append(f"{nt} -> {rhs}")
        if rhs == "#":
            return True

        for symbol in rhs:
            if symbol in non_terminals:
                if not parse_non_terminal(symbol):
                    return False
            elif position < len(tokens) and tokens[position] == symbol:
                position += 1
            else:
                actual = tokens[position] if position < len(tokens) else "$"
                trace.append(f"Error: expected '{symbol}', got '{actual}'")
                return False
        return True

    accepted = parse_non_terminal(start_symbol) and position == len(tokens)
    if accepted:
        trace.append("ACCEPT")
    else:
        if position < len(tokens):
            actual = tokens[position]
            trace.append(f"Error: unconsumed input starts at '{actual}'")

    print("\nRecursive-descent trace:")
    for step in trace:
        print(f"  {step}")
    return accepted


def main():
    print("=" * 65)
    print("       RECURSIVE-DESCENT PREDICTIVE PARSER")
    print("=" * 65)
    use_default = input("Use default arithmetic grammar? (Y/n): ").strip().lower()

    if use_default == "n":
        count = int(input("Enter number of production lines: "))
        lines = [input().strip() for _ in range(count)]
    else:
        lines = [
            "E->TX",
            "X->+TX|#",
            "T->FY",
            "Y->*FY|#",
            "F->(E)|i",
        ]

    try:
        productions, non_terminals, terminals = parse_grammar(lines)
    except ValueError as error:
        print(f"Invalid grammar: {error}")
        return

    start_symbol = non_terminals[0]
    first = compute_first(productions, non_terminals, terminals)
    follow = compute_follow(
        productions, start_symbol, non_terminals, terminals, first
    )

    input_string = input("Enter input string (default: 'i+i*i'): ").strip()
    if not input_string:
        input_string = "i+i*i"
    result = parse_input(
        input_string, start_symbol, productions, non_terminals,
        terminals, first, follow
    )
    print(f"\n>>> String {'ACCEPTED' if result else 'REJECTED'} <<<")


if __name__ == "__main__":
    main()

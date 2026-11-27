"""
Practical: Top-Down Backtracking Parser
Description:
    Tries grammar alternatives in order and backtracks when an alternative
    cannot match the remaining input. Grammar symbols are single characters;
    '#' represents epsilon. Left-recursive cycles at the same input position
    are skipped, so use a non-left-recursive grammar.
"""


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
        productions[lhs].extend(rhs_part.split("|"))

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


def parse_input(input_string, start_symbol, productions, non_terminals, terminals):
    tokens = list(input_string)
    if "$" in tokens:
        if tokens[-1] != "$":
            print("Error: '$' is only valid at the end of the input.")
            return False
        tokens.pop()
    if any(token not in terminals for token in tokens):
        print("Error: input contains a symbol not used as a grammar terminal.")
        return False

    def match_non_terminal(nt, position, active):
        key = (nt, position)
        if key in active:
            return []

        branch = active | {key}
        matches = []
        seen_positions = set()
        for rhs in productions[nt]:
            for end_position, derivation in match_sequence(
                    rhs, 0, position, branch):
                if end_position not in seen_positions:
                    matches.append(
                        (end_position, [f"{nt} -> {rhs}"] + derivation)
                    )
                    seen_positions.add(end_position)
        return matches

    def match_sequence(rhs, index, position, active):
        if rhs == "#":
            return match_sequence("", 0, position, active)
        if index == len(rhs):
            return [(position, [])]

        symbol = rhs[index]
        if symbol in non_terminals:
            candidates = match_non_terminal(symbol, position, active)
        elif position < len(tokens) and tokens[position] == symbol:
            candidates = [(position + 1, [])]
        else:
            return []

        results = []
        seen_positions = set()
        for next_position, derivation in candidates:
            for end_position, remaining_derivation in match_sequence(
                    rhs, index + 1, next_position, active):
                if end_position not in seen_positions:
                    results.append(
                        (end_position, derivation + remaining_derivation)
                    )
                    seen_positions.add(end_position)
        return results

    matches = match_non_terminal(start_symbol, 0, frozenset())
    for end_position, derivation in matches:
        if end_position == len(tokens):
            print("\nSuccessful derivation:")
            for production in derivation:
                print(f"  {production}")
            print("  ACCEPT")
            return True

    print("All applicable production alternatives were tried; input rejected.")
    return False


def main():
    print("=" * 60)
    print("          TOP-DOWN BACKTRACKING PARSER")
    print("=" * 60)
    print("Default grammar: S -> a S b | #")
    use_default = input("Use default grammar? (Y/n): ").strip().lower()

    if use_default == "n":
        count = int(input("Enter number of production lines: "))
        lines = [input().strip() for _ in range(count)]
    else:
        lines = ["S->aSb|#"]

    try:
        productions, non_terminals, terminals = parse_grammar(lines)
    except ValueError as error:
        print(f"Invalid grammar: {error}")
        return

    input_string = input("Enter input string (default: 'aabb'): ").strip()
    if not input_string:
        input_string = "aabb"
    result = parse_input(
        input_string, non_terminals[0], productions, non_terminals, terminals
    )
    print(f"\n>>> String {'ACCEPTED' if result else 'REJECTED'} <<<")


if __name__ == "__main__":
    main()

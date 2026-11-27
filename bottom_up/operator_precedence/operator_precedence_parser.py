"""
Practical: Operator-Precedence Parser
Description:
    Builds terminal precedence relations for arithmetic expressions and parses
    them with a shift-reduce stack. The operand is 'i'; operators are +, -, *,
    and /. Multiplication and division have higher precedence and operators
    of equal precedence are left-associative.
"""

OPERATORS = {"+": 1, "-": 1, "*": 2, "/": 2}
OPERANDS = {"i"}


def build_precedence_table():
    terminals = ["$", "(", ")", "i"] + list(OPERATORS)
    table = {left: {right: "" for right in terminals} for left in terminals}

    for right in OPERATORS:
        table["$"][right] = "<"
    table["$"]["("] = "<"
    table["$"]["i"] = "<"

    for right in list(OPERATORS) + ["(", "i"]:
        table["("][right] = "<"
    table["("][")"] = "="

    for left in OPERATORS:
        for right in OPERATORS:
            table[left][right] = (
                "<" if OPERATORS[left] < OPERATORS[right] else ">"
            )
        table[left]["("] = "<"
        table[left]["i"] = "<"
        table[left][")"] = ">"
        table[left]["$"] = ">"

    for right in list(OPERATORS) + [")", "$"]:
        table["i"][right] = ">"
        table[")"][right] = ">"

    return table, terminals


def parse_input(input_string, table):
    tokens = list(input_string)
    if "$" in tokens:
        if tokens[-1] != "$":
            print("Error: '$' is only valid at the end of the input.")
            return False
        tokens.pop()
    if any(token not in OPERATORS and token not in OPERANDS
           and token not in {"(", ")"} for token in tokens):
        print("Error: use 'i' for operands and +, -, *, / for operators.")
        return False
    tokens.append("$")

    productions = [
        ("E", ["i"]),
        ("E", ["(", "E", ")"]),
    ] + [("E", ["E", operator, "E"]) for operator in OPERATORS]
    stack = ["$"]
    position = 0
    visited = set()

    print(f"\n{'STACK':<25} {'INPUT':<20} ACTION")
    print("-" * 65)
    while True:
        configuration = (tuple(stack), position)
        if configuration in visited:
            print("Parser made no progress; input rejected.")
            return False
        visited.add(configuration)

        remaining = "".join(tokens[position:])
        if stack == ["$", "E"] and remaining == "$":
            print(f"{''.join(stack):<25} {remaining:<20} ACCEPT")
            return True

        top_terminal_index = max(
            index for index, symbol in enumerate(stack)
            if symbol in table
        )
        top_terminal = stack[top_terminal_index]
        lookahead = tokens[position]
        relation = table[top_terminal].get(lookahead, "")
        stack_text = "".join(stack)

        if relation in ("<", "=") and lookahead != "$":
            print(f"{stack_text:<25} {remaining:<20} Shift '{lookahead}'")
            stack.append(lookahead)
            position += 1
            continue

        if relation == ">":
            right_terminal_index = top_terminal_index
            boundary = None
            while right_terminal_index > 0:
                left_terminal_index = max(
                    index for index in range(right_terminal_index)
                    if stack[index] in table
                )
                left_terminal = stack[left_terminal_index]
                right_terminal = stack[right_terminal_index]
                if table[left_terminal].get(right_terminal, "") == "<":
                    boundary = left_terminal_index + 1
                    break
                right_terminal_index = left_terminal_index

            handle = stack[boundary:] if boundary is not None else []
            production = next(
                ((lhs, rhs) for lhs, rhs in productions if rhs == handle),
                None,
            )
            if production is None:
                print(f"{stack_text:<25} {remaining:<20} Reject (no handle)")
                return False

            lhs, rhs = production
            print(
                f"{stack_text:<25} {remaining:<20} "
                f"Reduce {lhs}->{''.join(rhs)}"
            )
            del stack[boundary:]
            stack.append(lhs)
            continue

        print(f"{stack_text:<25} {remaining:<20} Reject (no precedence relation)")
        return False


def main():
    print("=" * 65)
    print("          OPERATOR-PRECEDENCE PARSER")
    print("=" * 65)
    print("Grammar: E -> E+E | E-E | E*E | E/E | (E) | i")
    print("Precedence: *, / before +, -; operators are left-associative.")
    table, terminals = build_precedence_table()

    print("\nPrecedence table:")
    print(f"{'':<8}" + "".join(f"{symbol:<8}" for symbol in terminals))
    for left in terminals:
        print(f"{left:<8}" + "".join(
            f"{table[left][right] or '.':<8}" for right in terminals
        ))

    input_string = input("\nEnter input string (default: 'i+i*i'): ").strip()
    if not input_string:
        input_string = "i+i*i"
    result = parse_input(input_string, table)
    print(f"\n>>> String {'ACCEPTED' if result else 'REJECTED'} <<<")


if __name__ == "__main__":
    main()

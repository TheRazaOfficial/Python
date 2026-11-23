"""
Secure calculator.

Never uses eval() or exec(). The input is parsed into a syntax tree with `ast`,
and only whitelisted node types (numbers and basic math operators) are evaluated.
Anything else (names, function calls, attributes, strings, etc.) is rejected.
"""

import ast
import math
import operator

MAX_INPUT_LENGTH = 200       # blocks huge inputs
MAX_ABS_VALUE = 10 ** 100    # blocks giant numbers (memory/CPU abuse)
MAX_EXPONENT = 100           # blocks things like 9**9**9

BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class CalcError(Exception):
    """Raised for any invalid or unsafe input."""


def _check(value):
    """Make sure a value is a normal, finite, reasonably sized number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CalcError("Invalid number")
    if isinstance(value, float) and not math.isfinite(value):
        raise CalcError("Result is not a finite number")
    if abs(value) > MAX_ABS_VALUE:
        raise CalcError("Number too large")
    return value


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)

    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            return _check(node.value)
        raise CalcError("Only numbers are allowed")

    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return _check(UNARY_OPS[type(node.op)](_eval(node.operand)))

    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPS:
        left = _eval(node.left)
        right = _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise CalcError("Exponent too large")
        try:
            return _check(BINARY_OPS[type(node.op)](left, right))
        except ZeroDivisionError:
            raise CalcError("Division by zero")
        except OverflowError:
            raise CalcError("Number too large")

    raise CalcError("Unsupported expression")


def calculate(expression):
    """Safely evaluate a math expression string and return the result."""
    if not isinstance(expression, str):
        raise CalcError("Input must be text")
    expression = expression.strip()
    if not expression:
        raise CalcError("Empty input")
    if len(expression) > MAX_INPUT_LENGTH:
        raise CalcError("Input too long")

    try:
        tree = ast.parse(expression, mode="eval")
        return _eval(tree)
    except CalcError:
        raise
    except (SyntaxError, ValueError):
        raise CalcError("Invalid expression")
    except (RecursionError, MemoryError):
        raise CalcError("Expression too complex")


def main():
    print("Secure Calculator  (operators: + - * / // % ** and parentheses)")
    print("Type 'q' to quit.\n")
    while True:
        try:
            text = input("calc> ")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if text.strip().lower() in ("q", "quit", "exit"):
            print("Bye!")
            break
        try:
            print(calculate(text))
        except CalcError as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    main()

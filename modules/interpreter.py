import ast
import operator

HELP_TEXT = """Supported SPL commands:
AVERAGE(80,70,90)   -> 80.0
PASS(65)            -> True
ELIGIBLE(45,TRUE)   -> True
GRADE(85)           -> A

Rules: command names are case-insensitive; marks must be from 0 to 100.
ELIGIBLE(score, attendance) is True when score >= 40 and attendance is TRUE.
"""

def _split_arguments(text):
    """Split comma-separated arguments while respecting parentheses."""
    parts, current, depth = [], [], 0
    for char in text:
        if char == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            if depth < 0:
                raise ValueError("Mismatched parentheses.")
            current.append(char)
    if depth != 0:
        raise ValueError("Mismatched parentheses.")
    if current or text.strip():
        parts.append("".join(current).strip())
    return parts

def _number(value):
    try:
        result = float(value)
    except ValueError:
        raise ValueError(f"Expected a number, received '{value}'.")
    if not 0 <= result <= 100:
        raise ValueError("Marks must be between 0 and 100.")
    return result

def evaluate_command(command):
    try:
        if not isinstance(command, str) or not command.strip():
            raise ValueError("Please enter a command.")
        text = command.strip()
        open_paren = text.find("(")
        if open_paren <= 0 or not text.endswith(")"):
            raise ValueError("Use the format COMMAND(argument, argument).")
        name = text[:open_paren].strip().upper()
        args_text = text[open_paren + 1:-1].strip()
        args = _split_arguments(args_text) if args_text else []

        if name == "AVERAGE":
            if len(args) < 1:
                raise ValueError("AVERAGE requires at least one mark.")
            marks = [_number(arg) for arg in args]
            value = round(sum(marks) / len(marks), 2)
        elif name == "PASS":
            if len(args) != 1:
                raise ValueError("PASS requires exactly one mark.")
            value = _number(args[0]) >= 50
        elif name == "ELIGIBLE":
            if len(args) != 2:
                raise ValueError("ELIGIBLE requires a mark and TRUE or FALSE.")
            score = _number(args[0])
            attendance = args[1].strip().upper()
            if attendance not in ("TRUE", "FALSE"):
                raise ValueError("Second ELIGIBLE argument must be TRUE or FALSE.")
            value = score >= 40 and attendance == "TRUE"
        elif name == "GRADE":
            if len(args) != 1:
                raise ValueError("GRADE requires exactly one mark.")
            score = _number(args[0])
            value = "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 60 else "D" if score >= 50 else "F"
        else:
            raise ValueError(f"Unknown command '{name}'. See the command guide.")
        return {"ok": True, "value": value}
    except ValueError as error:
        return {"ok": False, "error": str(error)}

"""
Pseudocode-to-Python translator.

Supported pseudocode constructs
-------------------------------
    SET <var> TO <expression>
    IF <condition> THEN ... [ELSE ...] END IF
    FOR <var> FROM <start> TO <end> DO ... END FOR
    WHILE <condition> DO ... END WHILE
    CALL <function_name>(<args>)
    RETURN <expression>
    PRINT <expression>
    input("<field_name>")       -- read a data field from the UI
    output("<field_name>", val) -- write a value to the UI

Indentation in the output follows standard Python conventions.
"""

from __future__ import annotations

import re
import textwrap


class TranslationError(Exception):
    """Raised when a pseudocode line cannot be translated."""


def translate(pseudocode: str) -> str:
    """Translate a block of pseudocode into Python source code.

    Parameters
    ----------
    pseudocode:
        Multi-line pseudocode text.

    Returns
    -------
    str
        Equivalent Python source (without the ``def`` wrapper).
    """
    lines = textwrap.dedent(pseudocode).splitlines()
    result: list[str] = []
    indent = 0

    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        i += 1

        if not stripped or stripped.startswith("#"):
            result.append(_indent(indent, stripped))
            continue

        # --- END blocks (must come before openers) -------------------------
        if _match_end_if(stripped):
            indent = max(indent - 1, 0)
            continue

        if _match_end_for(stripped):
            indent = max(indent - 1, 0)
            continue

        if _match_end_while(stripped):
            indent = max(indent - 1, 0)
            continue

        # --- ELSE ----------------------------------------------------------
        if stripped.upper() == "ELSE":
            indent = max(indent - 1, 0)
            result.append(_indent(indent, "else:"))
            indent += 1
            continue

        # --- ELSE IF / ELIF ------------------------------------------------
        m = re.match(r"(?:ELSE\s+IF|ELIF)\s+(.+?)\s+THEN", stripped, re.IGNORECASE)
        if m:
            indent = max(indent - 1, 0)
            cond = _translate_expr(m.group(1))
            result.append(_indent(indent, f"elif {cond}:"))
            indent += 1
            continue

        # --- SET ... TO ... ------------------------------------------------
        m = re.match(r"SET\s+(\w+)\s+TO\s+(.+)", stripped, re.IGNORECASE)
        if m:
            var = m.group(1)
            expr = _translate_expr(m.group(2))
            result.append(_indent(indent, f"{var} = {expr}"))
            continue

        # --- IF ... THEN ---------------------------------------------------
        m = re.match(r"IF\s+(.+?)\s+THEN", stripped, re.IGNORECASE)
        if m:
            cond = _translate_expr(m.group(1))
            result.append(_indent(indent, f"if {cond}:"))
            indent += 1
            continue

        # --- FOR ... FROM ... TO ... DO ------------------------------------
        m = re.match(
            r"FOR\s+(\w+)\s+FROM\s+(.+?)\s+TO\s+(.+?)\s+DO",
            stripped,
            re.IGNORECASE,
        )
        if m:
            var = m.group(1)
            start = _translate_expr(m.group(2))
            end = _translate_expr(m.group(3))
            result.append(_indent(indent, f"for {var} in range({start}, {end} + 1):"))
            indent += 1
            continue

        # --- WHILE ... DO --------------------------------------------------
        m = re.match(r"WHILE\s+(.+?)\s+DO", stripped, re.IGNORECASE)
        if m:
            cond = _translate_expr(m.group(1))
            result.append(_indent(indent, f"while {cond}:"))
            indent += 1
            continue

        # --- CALL <func>(<args>) -------------------------------------------
        m = re.match(r"CALL\s+(\w+)\s*\(([^)]*)\)", stripped, re.IGNORECASE)
        if m:
            func = m.group(1)
            args = m.group(2).strip()
            result.append(_indent(indent, f"{func}({args})"))
            continue

        # --- RETURN --------------------------------------------------------
        m = re.match(r"RETURN\s+(.*)", stripped, re.IGNORECASE)
        if m:
            expr = _translate_expr(m.group(1))
            result.append(_indent(indent, f"return {expr}"))
            continue

        # --- PRINT ---------------------------------------------------------
        m = re.match(r"PRINT\s+(.*)", stripped, re.IGNORECASE)
        if m:
            expr = _translate_expr(m.group(1))
            result.append(_indent(indent, f"print({expr})"))
            continue

        # --- output("field", value) -- pass through ------------------------
        if stripped.lower().startswith("output(") or stripped.lower().startswith("input("):
            result.append(_indent(indent, _translate_expr(stripped)))
            continue

        # --- Fallback: emit as-is (likely a Python expression) -------------
        result.append(_indent(indent, _translate_expr(stripped)))

    return "\n".join(result)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _indent(level: int, line: str) -> str:
    return ("    " * level) + line


def _match_end_if(line: str) -> bool:
    return bool(re.match(r"END\s+IF", line, re.IGNORECASE))


def _match_end_for(line: str) -> bool:
    return bool(re.match(r"END\s+FOR", line, re.IGNORECASE))


def _match_end_while(line: str) -> bool:
    return bool(re.match(r"END\s+WHILE", line, re.IGNORECASE))


def _translate_expr(expr: str) -> str:
    """Translate simple pseudocode expression tokens into Python equivalents."""
    # Boolean operators
    expr = re.sub(r"\bAND\b", "and", expr)
    expr = re.sub(r"\bOR\b", "or", expr)
    expr = re.sub(r"\bNOT\b", "not", expr)
    expr = re.sub(r"\bTRUE\b", "True", expr, flags=re.IGNORECASE)
    expr = re.sub(r"\bFALSE\b", "False", expr, flags=re.IGNORECASE)
    # Comparison / assignment helpers
    expr = re.sub(r"<>", "!=", expr)
    expr = re.sub(r"\bMOD\b", "%", expr)
    # Convert single '=' (not part of ==, !=, <=, >=) into '==' for comparisons.
    # This uses a negative lookbehind/lookahead to avoid mangling existing operators.
    expr = re.sub(r"(?<![<>!=])=(?!=)", "==", expr)
    return expr

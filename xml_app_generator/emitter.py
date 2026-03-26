"""
Code emitter -- generates a standalone Python/tkinter application from an ApplicationSpec.
"""

from __future__ import annotations

import textwrap
from typing import Optional

from .models import ApplicationSpec, DataField, LogicFunction, UIElement, UISection, UIWindow
from .pseudocode import translate


def emit(spec: ApplicationSpec) -> str:
    """Generate a complete, runnable Python script from *spec*.

    The generated script uses only the standard-library ``tkinter`` module so
    it has zero external dependencies.

    Returns
    -------
    str
        Python source code that can be written to a ``.py`` file and executed.
    """
    parts: list[str] = []

    parts.append(_header(spec))
    parts.append(_data_vars_section(spec))
    parts.append(_logic_functions(spec))
    parts.append(_ui_builder(spec))
    parts.append(_main_block())

    return "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------

def _header(spec: ApplicationSpec) -> str:
    lines = [
        '"""',
        f"Auto-generated application: {spec.title}",
    ]
    if spec.description:
        lines.append(f"\n{spec.description}")
    lines.append(f"\nVersion: {spec.version}")
    lines.append('"""')
    lines.append("")
    lines.append("import tkinter as tk")
    lines.append("from tkinter import ttk, messagebox")
    return "\n".join(lines)


def _data_vars_section(spec: ApplicationSpec) -> str:
    """Emit the global dict that holds runtime data field values."""
    lines = [
        "# --- Data field storage ---",
        "# Maps field name -> tkinter StringVar (created after root window exists)",
        "_data_vars: dict[str, tk.StringVar] = {}",
        "",
        "",
        "def _get_field(name: str) -> str:",
        '    """Read the current value of a data field."""',
        "    var = _data_vars.get(name)",
        "    return var.get() if var else ''",
        "",
        "",
        "def _set_field(name: str, value) -> None:",
        '    """Write a value into a data field."""',
        "    var = _data_vars.get(name)",
        "    if var:",
        "        var.set(str(value))",
    ]
    return "\n".join(lines)


def _logic_functions(spec: ApplicationSpec) -> str:
    """Emit Python functions translated from pseudocode."""
    blocks: list[str] = ["# --- Application logic ---"]

    # Provide convenience aliases that the pseudocode can use
    blocks.append("")
    blocks.append("# Pseudocode helpers")
    blocks.append("def _input(field_name: str) -> str:")
    blocks.append("    return _get_field(field_name)")
    blocks.append("")
    blocks.append("def _output(field_name: str, value) -> None:")
    blocks.append("    _set_field(field_name, value)")

    for func in spec.functions:
        python_body = translate(func.pseudocode)
        # Replace pseudocode input()/output() calls with our helpers
        python_body = python_body.replace("input(", "_input(")
        python_body = python_body.replace("output(", "_output(")

        func_lines = [
            "",
            "",
            f"def {func.name}():",
            f'    """Auto-generated from pseudocode."""',
        ]
        if python_body.strip():
            # Indent body by one level inside the function
            for line in python_body.splitlines():
                func_lines.append("    " + line)
        else:
            func_lines.append("    pass")
        blocks.append("\n".join(func_lines))

    return "\n".join(blocks)


def _ui_builder(spec: ApplicationSpec) -> str:
    """Emit the ``build_ui`` function that creates all tkinter widgets."""
    win = spec.window or UIWindow()
    lines: list[str] = []

    lines.append("# --- UI construction ---")
    lines.append("")
    lines.append("")
    lines.append("def build_ui(root: tk.Tk) -> None:")
    lines.append(f'    """Build the application UI."""')
    lines.append(f"    root.title({_str(win.title)})")
    lines.append(f"    root.geometry('{win.width}x{win.height}')")
    lines.append(f"    root.minsize(400, 300)")
    lines.append("")

    # Create StringVars for every data field
    lines.append("    # Create data-field variables")
    for df in spec.data_fields:
        default = df.default or ""
        lines.append(
            f"    _data_vars[{_str(df.name)}] = tk.StringVar(value={_str(default)})"
        )
    lines.append("")

    # Main frame with padding
    lines.append("    main_frame = ttk.Frame(root, padding=10)")
    lines.append("    main_frame.pack(fill='both', expand=True)")
    lines.append("")

    if win.sections:
        for sec in win.sections:
            lines.extend(_emit_section(sec, parent="main_frame"))
    else:
        lines.append("    ttk.Label(main_frame, text='No UI defined.').pack()")

    return "\n".join(lines)


def _emit_section(sec: UISection, parent: str) -> list[str]:
    """Emit lines for a single UI section (LabelFrame)."""
    lines: list[str] = []
    if sec.name:
        frame_var = f"frame_{_safe_id(sec.name)}"
        lines.append(
            f"    {frame_var} = ttk.LabelFrame({parent}, text={_str(sec.name)}, padding=8)"
        )
        lines.append(f"    {frame_var}.pack(fill='x', padx=5, pady=5)")
        container = frame_var
    else:
        container = parent

    row = 0
    for elem in sec.elements:
        lines.extend(_emit_element(elem, container, row))
        row += 1

    lines.append("")
    return lines


def _emit_element(elem: UIElement, container: str, row: int) -> list[str]:
    """Emit lines for a single UI widget."""
    lines: list[str] = []
    indent = "    "

    if elem.kind == "Label":
        lines.append(
            f"{indent}ttk.Label({container}, text={_str(elem.text)}).grid("
            f"row={row}, column=0, columnspan=2, sticky='w', pady=2)"
        )

    elif elem.kind == "TextInput":
        var_ref = f"_data_vars[{_str(elem.bind)}]" if elem.bind else "tk.StringVar()"
        widget_name = f"entry_{_safe_id(elem.bind or str(row))}"
        lines.append(
            f"{indent}{widget_name} = ttk.Entry({container}, textvariable={var_ref}, width=40)"
        )
        lines.append(
            f"{indent}{widget_name}.grid(row={row}, column=0, columnspan=2, sticky='ew', pady=2)"
        )
        if elem.placeholder:
            lines.append(
                f"{indent}{widget_name}.insert(0, {_str(elem.placeholder)})"
            )

    elif elem.kind == "NumberInput":
        var_ref = f"_data_vars[{_str(elem.bind)}]" if elem.bind else "tk.StringVar()"
        widget_name = f"spin_{_safe_id(elem.bind or str(row))}"
        from_val = elem.min_value or "0"
        to_val = elem.max_value or "999999"
        lines.append(
            f"{indent}{widget_name} = ttk.Spinbox({container}, textvariable={var_ref}, "
            f"from_={from_val}, to={to_val}, width=15)"
        )
        lines.append(
            f"{indent}{widget_name}.grid(row={row}, column=0, columnspan=2, sticky='w', pady=2)"
        )

    elif elem.kind == "CheckBox":
        var_ref = f"_data_vars[{_str(elem.bind)}]" if elem.bind else "tk.StringVar()"
        widget_name = f"chk_{_safe_id(elem.bind or str(row))}"
        lines.append(
            f"{indent}{widget_name} = ttk.Checkbutton({container}, text={_str(elem.text)}, "
            f"variable={var_ref}, onvalue='1', offvalue='0')"
        )
        lines.append(
            f"{indent}{widget_name}.grid(row={row}, column=0, columnspan=2, sticky='w', pady=2)"
        )

    elif elem.kind == "Select":
        var_ref = f"_data_vars[{_str(elem.bind)}]" if elem.bind else "tk.StringVar()"
        widget_name = f"combo_{_safe_id(elem.bind or str(row))}"
        opts = repr(elem.options)
        lines.append(
            f"{indent}{widget_name} = ttk.Combobox({container}, textvariable={var_ref}, "
            f"values={opts}, state='readonly', width=30)"
        )
        lines.append(
            f"{indent}{widget_name}.grid(row={row}, column=0, columnspan=2, sticky='w', pady=2)"
        )
        if elem.default:
            lines.append(f"{indent}{widget_name}.set({_str(elem.default)})")

    elif elem.kind == "Button":
        cmd = elem.action if elem.action else "lambda: None"
        lines.append(
            f"{indent}ttk.Button({container}, text={_str(elem.text)}, command={cmd}).grid("
            f"row={row}, column=0, columnspan=2, pady=6)"
        )

    elif elem.kind == "TextOutput":
        var_ref = f"_data_vars[{_str(elem.bind)}]" if elem.bind else "tk.StringVar()"
        widget_name = f"out_{_safe_id(elem.bind or str(row))}"
        lines.append(
            f"{indent}{widget_name} = ttk.Label({container}, textvariable={var_ref}, "
            f"relief='sunken', anchor='w', padding=4)"
        )
        lines.append(
            f"{indent}{widget_name}.grid(row={row}, column=0, columnspan=2, sticky='ew', pady=2)"
        )

    return lines


def _main_block() -> str:
    return textwrap.dedent("""\
        # --- Entry point ---

        if __name__ == '__main__':
            root = tk.Tk()
            build_ui(root)
            root.mainloop()""")


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def _str(s: str) -> str:
    """Return a safely-quoted Python string literal."""
    return repr(s)


def _safe_id(name: str) -> str:
    """Turn an arbitrary name into a valid Python identifier fragment."""
    return "".join(ch if ch.isalnum() else "_" for ch in name).strip("_").lower()

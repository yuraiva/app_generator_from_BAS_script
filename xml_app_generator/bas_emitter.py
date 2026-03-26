"""
BAS project emitter -- generates a Python project skeleton from a BASProject.

Output structure::

    <output_dir>/
        main.py             -- entry point
        task.py             -- task class with function stubs
        settings_gui.py     -- tkinter settings GUI generated from ModelList
        resources.py        -- resource/settings dataclass
        Resources.xml       -- copy of the ModelList section for runtime use
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Optional

from .bas_parser import BASProject, BASResource


def emit_bas_project(
    project: BASProject,
    output_dir: Path,
    project_name: str = "generated_app",
) -> list[str]:
    """Generate a Python project skeleton from a BAS project spec.

    Parameters
    ----------
    project:
        Parsed BAS project.
    output_dir:
        Directory to write generated files into.
    project_name:
        Human-readable name used in comments/titles.

    Returns
    -------
    list[str]
        List of generated file paths (relative to *output_dir*).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    files: list[str] = []

    # 1. resources.py
    code = _emit_resources_module(project)
    (output_dir / "resources.py").write_text(code, encoding="utf-8")
    files.append("resources.py")

    # 2. settings_gui.py
    code = _emit_settings_gui(project, project_name)
    (output_dir / "settings_gui.py").write_text(code, encoding="utf-8")
    files.append("settings_gui.py")

    # 3. task.py
    code = _emit_task_module(project, project_name)
    (output_dir / "task.py").write_text(code, encoding="utf-8")
    files.append("task.py")

    # 4. main.py
    code = _emit_main(project_name)
    (output_dir / "main.py").write_text(code, encoding="utf-8")
    files.append("main.py")

    return files


# ---------------------------------------------------------------------------
# resources.py
# ---------------------------------------------------------------------------

def _emit_resources_module(project: BASProject) -> str:
    """Generate a resources module with a Settings dataclass."""
    lines = [
        '"""',
        "Auto-generated resource / settings definitions.",
        "",
        "Each field corresponds to a <Model> from the BAS ModelList.",
        '"""',
        "",
        "from dataclasses import dataclass, field",
        "from typing import Optional",
        "",
        "",
        "@dataclass",
        "class Settings:",
        '    """Application settings populated from the GUI or CLI."""',
        "",
    ]

    if not project.resources:
        lines.append("    pass")
    else:
        for res in project.resources:
            py_name = _to_python_name(res.name)
            comment = res.description_ru or res.description_en or res.name
            type_hint, default = _resource_type_hint(res)
            lines.append(f"    {py_name}: {type_hint} = {default}  # {comment}")

    lines.append("")
    return "\n".join(lines)


def _resource_type_hint(res: BASResource) -> tuple[str, str]:
    """Return (type_hint, default_literal) for a BAS resource."""
    if res.resource_type == "Checkbox":
        default = "True" if res.value == "1" else "False"
        return "bool", default
    elif res.resource_type == "FixedInteger":
        val = res.value if res.value else "0"
        try:
            int(val)
        except ValueError:
            val = "0"
        return "int", val
    elif res.resource_type == "Select":
        if res.options and 0 <= res.selected < len(res.options):
            default = repr(res.options[res.selected])
        elif res.options:
            default = repr(res.options[0])
        else:
            default = "''"
        return "str", default
    elif res.resource_type in ("LinesFromFile", "FilesFromDirectory"):
        default = repr(res.value) if res.value else "''"
        return "str", default
    else:
        default = repr(res.value) if res.value else "''"
        return "str", default


# ---------------------------------------------------------------------------
# settings_gui.py
# ---------------------------------------------------------------------------

def _emit_settings_gui(project: BASProject, project_name: str) -> str:
    """Generate a tkinter settings GUI from ModelList."""
    parts: list[str] = []

    parts.append(textwrap.dedent(f'''\
        """
        Auto-generated settings GUI for: {project_name}

        Reads resource definitions and builds a tkinter form for configuring
        the application before launch.
        """

        import tkinter as tk
        from tkinter import ttk, filedialog
        from resources import Settings


        class SettingsGUI:
            """Settings dialog built from BAS ModelList."""

            def __init__(self, root: tk.Tk):
                self.root = root
                self.root.title("Settings: {project_name}")
                self.root.minsize(550, 400)
                self.confirmed = False
                self.vars: dict[str, tk.Variable] = {{}}

                main = ttk.Frame(root, padding=10)
                main.pack(fill="both", expand=True)

                # Notebook for sections
                self.notebook = ttk.Notebook(main)
                self.notebook.pack(fill="both", expand=True, pady=(0, 10))
                self._sections: dict[str, ttk.Frame] = {{}}
                self._rows: dict[str, int] = {{}}

    '''))

    # Build widgets for each resource
    parts.append("        # --- Build widgets ---\n")
    for res in project.resources:
        if not res.visible:
            continue
        parts.append(_emit_gui_widget(res))

    parts.append(textwrap.dedent('''\
                # Start button
                ttk.Button(main, text="Start", command=self._on_start).pack(
                    side="right", pady=5
                )

            def _get_section(self, name: str) -> ttk.Frame:
                """Get or create a notebook tab for the given section."""
                if not name:
                    name = "General"
                if name not in self._sections:
                    frame = ttk.Frame(self.notebook, padding=8)
                    frame.columnconfigure(1, weight=1)
                    self.notebook.add(frame, text=name)
                    self._sections[name] = frame
                    self._rows[name] = 0
                return self._sections[name]

            def _next_row(self, section: str) -> int:
                if section not in self._rows:
                    self._rows[section] = 0
                r = self._rows[section]
                self._rows[section] = r + 1
                return r

            def _on_start(self):
                self.confirmed = True
                self.root.destroy()

            def get_settings(self) -> Settings:
                """Collect current values into a Settings instance."""
                kwargs = {}
                for key, var in self.vars.items():
                    val = var.get()
                    kwargs[key] = val
                return Settings(**kwargs)


        def run_settings_gui() -> Settings | None:
            """Show the settings dialog and return the result, or None if cancelled."""
            root = tk.Tk()
            gui = SettingsGUI(root)
            root.mainloop()
            if gui.confirmed:
                return gui.get_settings()
            return None
    '''))

    return "\n".join(parts)


def _emit_gui_widget(res: BASResource) -> str:
    """Emit Python lines that create a tkinter widget for a single resource."""
    py_name = _to_python_name(res.name)
    section = res.section_ru or "General"
    label_text = res.description_ru or res.description_en or res.name
    indent = "        "

    lines = [f"{indent}# --- {res.name} ---"]
    lines.append(f"{indent}_{py_name}_sec = self._get_section({repr(section)})")
    lines.append(f"{indent}_{py_name}_row = self._next_row({repr(section)})")

    if res.resource_type == "Checkbox":
        default = "True" if res.value == "1" else "False"
        lines.append(
            f"{indent}self.vars[{repr(py_name)}] = tk.BooleanVar(value={default})"
        )
        lines.append(
            f"{indent}ttk.Checkbutton(_{py_name}_sec, text={repr(label_text)}, "
            f"variable=self.vars[{repr(py_name)}]).grid("
            f"row=_{py_name}_row, column=0, columnspan=2, sticky='w', pady=2)"
        )

    elif res.resource_type == "FixedInteger":
        from_val = res.min_value or "0"
        to_val = res.max_value or "999999"
        lines.append(
            f"{indent}self.vars[{repr(py_name)}] = tk.IntVar(value={res.value or 0})"
        )
        lines.append(
            f"{indent}ttk.Label(_{py_name}_sec, text={repr(label_text)}).grid("
            f"row=_{py_name}_row, column=0, sticky='w', pady=2)"
        )
        lines.append(
            f"{indent}ttk.Spinbox(_{py_name}_sec, textvariable=self.vars[{repr(py_name)}], "
            f"from_={from_val}, to={to_val}, width=12).grid("
            f"row=_{py_name}_row, column=1, sticky='w', pady=2)"
        )

    elif res.resource_type == "Select":
        options = repr(res.options)
        default_val = res.options[res.selected] if res.options and 0 <= res.selected < len(res.options) else ""
        lines.append(
            f"{indent}self.vars[{repr(py_name)}] = tk.StringVar(value={repr(default_val)})"
        )
        lines.append(
            f"{indent}ttk.Label(_{py_name}_sec, text={repr(label_text)}).grid("
            f"row=_{py_name}_row, column=0, sticky='w', pady=2)"
        )
        lines.append(
            f"{indent}ttk.Combobox(_{py_name}_sec, textvariable=self.vars[{repr(py_name)}], "
            f"values={options}, state='readonly', width=30).grid("
            f"row=_{py_name}_row, column=1, sticky='w', pady=2)"
        )

    elif res.resource_type in ("LinesFromFile", "FilesFromDirectory"):
        lines.append(
            f"{indent}self.vars[{repr(py_name)}] = tk.StringVar(value={repr(res.value)})"
        )
        lines.append(
            f"{indent}ttk.Label(_{py_name}_sec, text={repr(label_text)}).grid("
            f"row=_{py_name}_row, column=0, sticky='w', pady=2)"
        )
        browse_cmd = "filedialog.askopenfilename" if res.resource_type == "LinesFromFile" else "filedialog.askdirectory"
        lines.append(
            f"{indent}_frm_{py_name} = ttk.Frame(_{py_name}_sec)"
        )
        lines.append(
            f"{indent}_frm_{py_name}.grid(row=_{py_name}_row, column=1, sticky='ew', pady=2)"
        )
        lines.append(
            f"{indent}ttk.Entry(_frm_{py_name}, textvariable=self.vars[{repr(py_name)}], width=35).pack(side='left', fill='x', expand=True)"
        )
        lines.append(
            f"{indent}ttk.Button(_frm_{py_name}, text='...', width=3, "
            f"command=lambda: self.vars[{repr(py_name)}].set("
            f"{browse_cmd}() or self.vars[{repr(py_name)}].get())).pack(side='right')"
        )

    else:  # FixedString or unknown
        lines.append(
            f"{indent}self.vars[{repr(py_name)}] = tk.StringVar(value={repr(res.value)})"
        )
        lines.append(
            f"{indent}ttk.Label(_{py_name}_sec, text={repr(label_text)}).grid("
            f"row=_{py_name}_row, column=0, sticky='w', pady=2)"
        )
        lines.append(
            f"{indent}ttk.Entry(_{py_name}_sec, textvariable=self.vars[{repr(py_name)}], width=40).grid("
            f"row=_{py_name}_row, column=1, sticky='ew', pady=2)"
        )

    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# task.py
# ---------------------------------------------------------------------------

def _emit_task_module(project: BASProject, project_name: str) -> str:
    """Generate a task module with function stubs from the BAS script."""
    lines = [
        '"""',
        f"Auto-generated task module for: {project_name}",
        "",
        "Contains function stubs extracted from the BAS script.",
        "Implement each function to replicate the original BAS logic in Python.",
        '"""',
        "",
        "import logging",
        "from resources import Settings",
        "",
        "",
        "logger = logging.getLogger(__name__)",
        "",
    ]

    # Emit resource references as comments
    if project.resource_refs:
        lines.append("# Resources referenced in the original BAS script:")
        for ref in project.resource_refs:
            lines.append(f"#   - {ref}")
        lines.append("")

    # Emit section names as comments (high-level flow)
    if project.section_names:
        lines.append("# High-level execution flow (section names):")
        for i, name in enumerate(project.section_names, 1):
            # Sanitize for safe inclusion in Python source
            safe_name = _sanitize_comment(name)
            lines.append(f"#   {i}. {safe_name}")
        lines.append("")

    lines.append("")
    lines.append("class Task:")
    lines.append(f'    """Main task implementing the logic of {project_name}."""')
    lines.append("")
    lines.append("    def __init__(self, settings: Settings):")
    lines.append("        self.settings = settings")
    lines.append('        self.logger = logging.getLogger(f"{__name__}.Task")')
    lines.append("")
    lines.append("    def run(self):")
    lines.append('        """Main entry point. Orchestrates the task execution."""')
    lines.append('        self.logger.info("Starting task...")')

    # Call extracted functions in order
    for func in project.functions:
        lines.append(f"        self.{func.name}()")

    lines.append('        self.logger.info("Task finished.")')
    lines.append("")

    # Emit function stubs
    for func in project.functions:
        comment = _sanitize_comment(func.comment) if func.comment else f"Stub for BAS function: {func.name}"
        lines.append(f"    def {func.name}(self):")
        lines.append(f'        """{comment}"""')
        lines.append(f'        # TODO: implement (ported from BAS script)')
        lines.append(f"        raise NotImplementedError({repr(func.name)})")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# main.py
# ---------------------------------------------------------------------------

def _emit_main(project_name: str) -> str:
    return textwrap.dedent(f'''\
        """
        Entry point for: {project_name}

        1. Shows the settings GUI
        2. Runs the task with the confirmed settings
        """

        import logging
        import sys

        from settings_gui import run_settings_gui
        from task import Task


        def main():
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s %(name)-25s %(levelname)-8s %(message)s",
                stream=sys.stdout,
            )
            logger = logging.getLogger(__name__)

            logger.info("Launching settings GUI...")
            settings = run_settings_gui()

            if settings is None:
                logger.info("Settings dialog was cancelled. Exiting.")
                return

            logger.info("Settings confirmed. Starting task...")
            task = Task(settings)
            task.run()


        if __name__ == "__main__":
            main()
    ''')


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def _sanitize_comment(text: str) -> str:
    """Sanitize text for safe inclusion in Python source comments/docstrings.

    Replaces characters that could cause SyntaxError when present in
    Python source files (e.g. certain decoded Unicode artifacts).
    """
    # Keep only printable ASCII + common Unicode (Cyrillic, Latin, etc.)
    # Replace newlines with spaces to keep comments single-line
    text = text.replace("\n", " ").replace("\r", "")
    # Remove any characters that aren't safe for Python source
    safe = []
    for ch in text:
        cp = ord(ch)
        if 32 <= cp < 127:  # ASCII printable
            safe.append(ch)
        elif 0x0400 <= cp <= 0x04FF:  # Cyrillic
            safe.append(ch)
        elif 0x00C0 <= cp <= 0x024F:  # Latin Extended
            safe.append(ch)
        elif cp in (0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D):  # common punctuation
            safe.append(ch)
        elif ch in "\t":
            safe.append(" ")
        else:
            safe.append(" ")
    return "".join(safe).strip()


def _to_python_name(name: str) -> str:
    """Convert a BAS resource name to a valid Python identifier."""
    result = ""
    for ch in name:
        if ch.isalnum() or ch == "_":
            result += ch
        elif ch in " -":
            result += "_"
        # skip other characters (Cyrillic, etc.)
        elif "\u0400" <= ch <= "\u04FF":
            # Transliterate common Cyrillic
            result += _transliterate_char(ch)
        else:
            result += "_"
    # Clean up
    result = result.strip("_")
    result = result.replace("__", "_").replace("__", "_")
    if not result or result[0].isdigit():
        result = "var_" + result
    return result.lower()


_CYRILLIC_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}


def _transliterate_char(ch: str) -> str:
    lower = ch.lower()
    mapped = _CYRILLIC_MAP.get(lower, "")
    if ch.isupper() and mapped:
        return mapped.capitalize()
    return mapped

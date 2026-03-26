"""
Main orchestrator -- ties parsing, translation, and emission together.

Supports two XML formats:
1. Custom ``<Application>`` format -- generates a single .py file
2. BAS ``<BrowserAutomationStudioProject>`` format -- generates a project directory
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

from .parser import parse_xml
from .emitter import emit
from .models import ApplicationSpec
from .bas_parser import parse_bas_xml, is_bas_xml, BASProject
from .bas_emitter import emit_bas_project


def generate(source: Union[str, Path], output_path: Union[str, Path, None] = None) -> str:
    """Parse an XML spec and generate a Python application.

    Parameters
    ----------
    source:
        Path to the XML file or raw XML string.
    output_path:
        If provided, the generated code is written to this file.

    Returns
    -------
    str
        The generated Python source code.
    """
    spec: ApplicationSpec = parse_xml(source)
    code: str = emit(spec)

    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(code, encoding="utf-8")

    return code


def generate_bas(
    source: Union[str, Path],
    output_dir: Union[str, Path],
    project_name: str = "",
) -> list[str]:
    """Parse a BAS XML project and generate a Python project skeleton.

    Parameters
    ----------
    source:
        Path to the BAS XML file or raw XML string.
    output_dir:
        Directory to write the generated project into.
    project_name:
        Human-readable project name. If empty, derived from filename.

    Returns
    -------
    list[str]
        List of generated file names.
    """
    project: BASProject = parse_bas_xml(source)

    if not project_name:
        if isinstance(source, Path):
            project_name = source.stem
        elif isinstance(source, str) and not source.lstrip().startswith("<"):
            project_name = Path(source).stem
        else:
            project_name = "generated_app"

    out = Path(output_dir)
    return emit_bas_project(project, out, project_name)

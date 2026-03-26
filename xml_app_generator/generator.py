"""
Main orchestrator -- ties parsing, translation, and emission together.
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

from .parser import parse_xml
from .emitter import emit
from .models import ApplicationSpec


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

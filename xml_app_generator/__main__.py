"""
CLI entry point for the XML Application Generator.

Usage:
    # Custom <Application> XML -> single .py file
    python -m xml_app_generator <input.xml> [-o output.py]

    # BAS project XML -> Python project directory
    python -m xml_app_generator <input.xml> -o output_dir/

Format is auto-detected from the XML content.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from .bas_parser import is_bas_xml
from .generator import generate, generate_bas


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog="xml-app-gen",
        description=(
            "Generate a runnable Python application from an XML specification.\n"
            "Supports both custom <Application> XML and BAS project XML formats."
        ),
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Path to the XML specification file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help=(
            "Output path. For custom XML: a .py file (omit to print to stdout). "
            "For BAS XML: a directory for the generated project."
        ),
    )
    parser.add_argument(
        "--name",
        type=str,
        default="",
        help="Project name (used in comments/titles). Derived from filename if omitted.",
    )
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Auto-detect format
    if is_bas_xml(args.input):
        _handle_bas(args)
    else:
        _handle_custom(args)


def _handle_custom(args: argparse.Namespace) -> None:
    """Handle custom <Application> XML format."""
    code = generate(args.input, args.output)
    if args.output:
        print(f"Generated application written to: {args.output}")
    else:
        print(code)


def _handle_bas(args: argparse.Namespace) -> None:
    """Handle BAS <BrowserAutomationStudioProject> XML format."""
    output_dir = args.output
    if output_dir is None:
        output_dir = Path(args.input.stem + "_project")
        print(f"No output directory specified, using: {output_dir}/")

    name = args.name or args.input.stem
    files = generate_bas(args.input, output_dir, project_name=name)

    print(f"Generated BAS project in: {output_dir}/")
    for f in files:
        print(f"  - {f}")
    print(f"\nTo run: python {output_dir}/main.py")


if __name__ == "__main__":
    main()

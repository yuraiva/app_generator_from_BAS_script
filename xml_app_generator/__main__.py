"""
CLI entry point for the XML Application Generator.

Usage:
    python -m xml_app_generator <input.xml> [-o output.py]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from .generator import generate


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog="xml-app-gen",
        description="Generate a runnable Python/tkinter application from an XML specification.",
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
        help="Path for the generated Python file. If omitted, prints to stdout.",
    )
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    code = generate(args.input, args.output)

    if args.output:
        print(f"Generated application written to: {args.output}")
    else:
        print(code)


if __name__ == "__main__":
    main()

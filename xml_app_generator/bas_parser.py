"""
BAS (Browser Automation Studio) XML parser.

Parses ``<BrowserAutomationStudioProject>`` files that contain:
- ``<Script>``   -- BAS JavaScript DSL (CDATA)
- ``<ModelList>`` -- UI / resource definitions (settings panel)
- ``<Modules>``  -- required BAS modules

The parser extracts:
1. Raw script text
2. Structured list of resource models (settings)
3. Function names and high-level flow from the script
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Union


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class BASResource:
    """A single resource / setting from ``<ModelList>``."""

    name: str
    description_ru: str = ""
    description_en: str = ""
    section_ru: str = ""
    section_en: str = ""
    resource_type: str = ""  # FixedString, FixedInteger, Checkbox, Select,
    #                          LinesFromFile, FilesFromDirectory
    value: str = ""
    visible: bool = True
    enabled: bool = True
    hint_ru: str = ""
    hint_en: str = ""
    hint_visible: bool = False
    # Visibility conditions
    visibility_condition_variable: str = ""
    visibility_condition_value: str = ""
    # Type-specific fields
    options: list[str] = field(default_factory=list)  # For Select
    selected: int = 0  # For Select
    min_value: Optional[str] = None  # For FixedInteger
    max_value: Optional[str] = None  # For FixedInteger
    not_empty: bool = False  # For FixedString
    multiline: bool = False  # For FixedString
    # LinesFromFile / FilesFromDirectory specifics
    clean: bool = False
    read: bool = True
    mix: bool = False
    max_success: int = 1
    max_fail: int = 3
    max_simultaneous: int = 1
    interval: int = 5000


@dataclass
class BASFunction:
    """A function extracted from the BAS script."""

    name: str
    comment: str = ""  # extracted comment/description


@dataclass
class BASProject:
    """Parsed BAS project specification."""

    script_raw: str = ""
    resources: list[BASResource] = field(default_factory=list)
    functions: list[BASFunction] = field(default_factory=list)
    resource_refs: list[str] = field(default_factory=list)  # RS("name") references
    modules: list[str] = field(default_factory=list)
    section_names: list[str] = field(default_factory=list)


class BASParserError(Exception):
    """Raised when a BAS XML file cannot be parsed."""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_bas_xml(source: Union[str, Path]) -> BASProject:
    """Parse a BAS XML file into a ``BASProject``.

    Parameters
    ----------
    source:
        Path to the BAS XML file, or raw XML string.

    Returns
    -------
    BASProject
    """
    try:
        if isinstance(source, Path) or (
            isinstance(source, str) and not source.lstrip().startswith("<")
        ):
            tree = ET.parse(source)
            root = tree.getroot()
        else:
            root = ET.fromstring(source)
    except ET.ParseError as exc:
        raise BASParserError(f"Invalid XML: {exc}") from exc

    if root.tag != "BrowserAutomationStudioProject":
        raise BASParserError(
            f"Expected <BrowserAutomationStudioProject>, got <{root.tag}>"
        )

    project = BASProject()

    # -- Script ----------------------------------------------------------------
    script_el = root.find("Script")
    if script_el is not None and script_el.text:
        project.script_raw = script_el.text.strip()

    # -- ModelList -------------------------------------------------------------
    model_list = root.find(".//ModelList")
    if model_list is not None:
        for model_el in model_list.findall("Model"):
            project.resources.append(_parse_model(model_el))

    # -- Modules ---------------------------------------------------------------
    modules_el = root.find("Modules")
    if modules_el is not None and modules_el.text:
        project.modules = [
            m.strip() for m in modules_el.text.split(";") if m.strip()
        ]

    # -- Analyze script --------------------------------------------------------
    if project.script_raw:
        project.functions = _extract_functions(project.script_raw)
        project.resource_refs = _extract_resource_refs(project.script_raw)
        project.section_names = _extract_section_names(project.script_raw)

    return project


def is_bas_xml(source: Union[str, Path]) -> bool:
    """Quick check whether *source* looks like a BAS project file."""
    try:
        if isinstance(source, Path) or (
            isinstance(source, str) and not source.lstrip().startswith("<")
        ):
            # Just read the first 500 bytes
            with open(source, "r", encoding="utf-8", errors="replace") as fh:
                head = fh.read(500)
        else:
            head = source[:500]
        return "BrowserAutomationStudioProject" in head
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Internal helpers -- ModelList
# ---------------------------------------------------------------------------

def _parse_model(el: ET.Element) -> BASResource:
    name_el = el.find("Name")
    name = name_el.text.strip() if name_el is not None and name_el.text else ""

    desc_el = el.find("Description")
    desc_ru = desc_el.attrib.get("ru", name) if desc_el is not None else name
    desc_en = desc_el.attrib.get("en", name) if desc_el is not None else name

    sec_el = el.find("SectionName")
    sec_ru = sec_el.attrib.get("ru", "") if sec_el is not None else ""
    sec_en = sec_el.attrib.get("en", "") if sec_el is not None else ""

    type_el = el.find("Type")
    rtype = type_el.text.strip() if type_el is not None and type_el.text else ""

    val_el = el.find("Value")
    value = val_el.text.strip() if val_el is not None and val_el.text else ""

    vis_el = el.find("Visible")
    visible = vis_el.text.strip() != "0" if vis_el is not None and vis_el.text else True

    ena_el = el.find("Enabled")
    enabled = ena_el.text.strip() != "0" if ena_el is not None and ena_el.text else True

    hint_vis_el = el.find("HintVisible")
    hint_visible = (
        hint_vis_el.text.strip() == "1"
        if hint_vis_el is not None and hint_vis_el.text
        else False
    )
    hint_el = el.find("Hint")
    hint_ru = hint_el.attrib.get("ru", "") if hint_el is not None else ""
    hint_en = hint_el.attrib.get("en", "") if hint_el is not None else ""

    vcv_el = el.find("VisibilityConditionVariable")
    vcval_el = el.find("VisibilityConditionValue")
    vis_cond_var = vcv_el.text.strip() if vcv_el is not None and vcv_el.text else ""
    vis_cond_val = vcval_el.text.strip() if vcval_el is not None and vcval_el.text else ""

    res = BASResource(
        name=name,
        description_ru=desc_ru,
        description_en=desc_en,
        section_ru=sec_ru,
        section_en=sec_en,
        resource_type=rtype,
        value=value,
        visible=visible,
        enabled=enabled,
        hint_ru=hint_ru,
        hint_en=hint_en,
        hint_visible=hint_visible,
        visibility_condition_variable=vis_cond_var,
        visibility_condition_value=vis_cond_val,
    )

    # Type-specific fields
    if rtype == "Select":
        vals_el = el.find("Values")
        if vals_el is not None and vals_el.text:
            res.options = [v.strip() for v in vals_el.text.split("\n") if v.strip()]
        sel_el = el.find("Selected")
        if sel_el is not None and sel_el.text:
            try:
                res.selected = int(sel_el.text.strip())
            except ValueError:
                pass

    elif rtype == "FixedInteger":
        mn = el.find("MinValue")
        mx = el.find("MaxValue")
        res.min_value = mn.text.strip() if mn is not None and mn.text else None
        res.max_value = mx.text.strip() if mx is not None and mx.text else None

    elif rtype == "FixedString":
        ne = el.find("NotEmpty")
        res.not_empty = ne.text.strip() == "1" if ne is not None and ne.text else False
        ml = el.find("MultiLine")
        res.multiline = ml.text.strip() == "1" if ml is not None and ml.text else False

    elif rtype in ("LinesFromFile", "FilesFromDirectory"):
        for tag, attr, default in [
            ("Clean", "clean", False),
            ("Read", "read", True),
            ("Mix", "mix", False),
        ]:
            node = el.find(tag)
            setattr(res, attr, node.text.strip() == "1" if node is not None and node.text else default)
        for tag, attr, default in [
            ("MaxSuccess", "max_success", 1),
            ("MaxFail", "max_fail", 3),
            ("MaxSimultaneous", "max_simultaneous", 1),
            ("Interval", "interval", 5000),
        ]:
            node = el.find(tag)
            try:
                setattr(res, attr, int(node.text.strip()) if node is not None and node.text else default)
            except ValueError:
                setattr(res, attr, default)

    return res


# ---------------------------------------------------------------------------
# Internal helpers -- Script analysis
# ---------------------------------------------------------------------------

def _extract_functions(script: str) -> list[BASFunction]:
    """Extract top-level function definitions from a BAS script."""
    funcs: list[BASFunction] = []
    seen: set[str] = set()
    for m in re.finditer(r"function\s+(\w+)\s*\(", script):
        name = m.group(1)
        if name not in seen:
            seen.add(name)
            # Try to grab a preceding comment
            start = max(0, m.start() - 200)
            preceding = script[start : m.start()]
            comment = ""
            comment_match = re.search(r"//\s*(.+?)$", preceding, re.MULTILINE)
            if comment_match:
                comment = comment_match.group(1).strip()
            funcs.append(BASFunction(name=name, comment=comment))
    return funcs


def _extract_resource_refs(script: str) -> list[str]:
    """Extract resource names referenced via RS("name", ...)."""
    refs: list[str] = []
    seen: set[str] = set()
    for m in re.finditer(r'RS\(\s*"([^"]+)"', script):
        name = m.group(1)
        if name not in seen:
            seen.add(name)
            refs.append(name)
    return refs


def _extract_section_names(script: str) -> list[str]:
    """Extract human-readable section names from section_start() metadata."""
    names: list[str] = []
    # Match section_start("..."), handling escaped quotes inside the string
    for m in re.finditer(r'section_start\("((?:[^"\\]|\\.)*)"\s*,', script):
        raw = m.group(1)
        if not raw:
            continue
        # BAS may encode JSON with unicode escapes (\u007b) or with backslash-escaped quotes
        for attempt_raw in [raw]:
            try:
                # Try unicode_escape decoding first (handles \u007b style)
                decoded = attempt_raw.encode("utf-8").decode("unicode_escape")
                data = json.loads(decoded)
                if "n" in data:
                    name = data["n"]
                    if name and name not in names:
                        names.append(name)
                    break
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
            # Try direct JSON parse with unescaped quotes
            try:
                cleaned = attempt_raw.replace('\\"', '"')
                data = json.loads(cleaned)
                if "n" in data:
                    name = data["n"]
                    if name and name not in names:
                        names.append(name)
                    break
            except (json.JSONDecodeError, ValueError):
                pass
    return names

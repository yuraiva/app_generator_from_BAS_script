"""
Data models representing the parsed XML application specification.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Data definitions
# ---------------------------------------------------------------------------

@dataclass
class DataField:
    """A single input or output data field."""

    name: str
    direction: str  # "input" or "output"
    data_type: str  # "string", "integer", "float", "boolean"
    required: bool = True
    default: Optional[str] = None
    description: str = ""
    min_value: Optional[str] = None
    max_value: Optional[str] = None


# ---------------------------------------------------------------------------
# UI definitions
# ---------------------------------------------------------------------------

@dataclass
class UIElement:
    """A single UI widget."""

    kind: str  # "Label", "TextInput", "NumberInput", "CheckBox", "Button",
    #            "TextOutput", "Select"
    text: str = ""
    bind: str = ""  # name of the DataField this widget is bound to
    action: str = ""  # name of a Logic function triggered by the widget
    placeholder: str = ""
    default: str = ""
    min_value: Optional[str] = None
    max_value: Optional[str] = None
    options: list[str] = field(default_factory=list)


@dataclass
class UISection:
    """A group of UI elements under a common heading."""

    name: str
    elements: list[UIElement] = field(default_factory=list)


@dataclass
class UIWindow:
    """Top-level window specification."""

    title: str = "Application"
    width: int = 500
    height: int = 400
    sections: list[UISection] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Logic definitions
# ---------------------------------------------------------------------------

@dataclass
class LogicFunction:
    """A named function whose body is written in pseudocode."""

    name: str
    pseudocode: str  # raw pseudocode text


# ---------------------------------------------------------------------------
# Top-level application spec
# ---------------------------------------------------------------------------

@dataclass
class ApplicationSpec:
    """Complete application specification parsed from XML."""

    name: str = "GeneratedApp"
    version: str = "1.0"
    title: str = "Generated Application"
    description: str = ""
    data_fields: list[DataField] = field(default_factory=list)
    window: Optional[UIWindow] = None
    functions: list[LogicFunction] = field(default_factory=list)

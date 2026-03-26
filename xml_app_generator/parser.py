"""
XML parser -- converts an XML application specification into an ApplicationSpec.

Expected XML structure:

    <Application name="MyApp" version="1.0">
      <Meta>
        <Title>My Application</Title>
        <Description>Short description</Description>
      </Meta>
      <Data>
        <Input  name="x" type="string" required="true" description="..." />
        <Output name="y" type="string" description="..." />
      </Data>
      <UI>
        <Window title="Main" width="500" height="400">
          <Section name="Group 1">
            <Label text="..." />
            <TextInput  bind="x" placeholder="..." />
            <NumberInput bind="n" min="0" max="100" default="0" />
            <CheckBox bind="flag" text="Enable" />
            <Select bind="choice" options="a,b,c" default="a" />
            <Button text="Run" action="do_stuff" />
            <TextOutput bind="y" />
          </Section>
        </Window>
      </UI>
      <Logic>
        <Function name="do_stuff">
          <Pseudocode>
            SET result TO input("x")
            output("y", result)
          </Pseudocode>
        </Function>
      </Logic>
    </Application>
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Union

from .models import (
    ApplicationSpec,
    DataField,
    LogicFunction,
    UIElement,
    UISection,
    UIWindow,
)


class ParserError(Exception):
    """Raised when the XML cannot be parsed into a valid spec."""


def parse_xml(source: Union[str, Path]) -> ApplicationSpec:
    """Parse an XML file or string into an ``ApplicationSpec``.

    Parameters
    ----------
    source:
        Either a filesystem path (``str`` / ``Path``) pointing at an XML file,
        or a raw XML string (must start with ``<``).

    Returns
    -------
    ApplicationSpec
        Fully-populated application specification.

    Raises
    ------
    ParserError
        If the XML is malformed or missing required elements.
    """

    try:
        if isinstance(source, Path) or (isinstance(source, str) and not source.lstrip().startswith("<")):
            tree = ET.parse(source)
            root = tree.getroot()
        else:
            root = ET.fromstring(source)
    except ET.ParseError as exc:
        raise ParserError(f"Invalid XML: {exc}") from exc

    if root.tag != "Application":
        raise ParserError(
            f"Root element must be <Application>, got <{root.tag}>"
        )

    spec = ApplicationSpec(
        name=root.attrib.get("name", "GeneratedApp"),
        version=root.attrib.get("version", "1.0"),
    )

    # -- Meta ------------------------------------------------------------------
    meta = root.find("Meta")
    if meta is not None:
        title_el = meta.find("Title")
        if title_el is not None and title_el.text:
            spec.title = title_el.text.strip()
        desc_el = meta.find("Description")
        if desc_el is not None and desc_el.text:
            spec.description = desc_el.text.strip()

    # -- Data ------------------------------------------------------------------
    data_section = root.find("Data")
    if data_section is not None:
        for child in data_section:
            if child.tag not in ("Input", "Output"):
                continue
            spec.data_fields.append(_parse_data_field(child))

    # -- UI --------------------------------------------------------------------
    ui_section = root.find("UI")
    if ui_section is not None:
        window_el = ui_section.find("Window")
        if window_el is not None:
            spec.window = _parse_window(window_el)

    # -- Logic -----------------------------------------------------------------
    logic_section = root.find("Logic")
    if logic_section is not None:
        for func_el in logic_section.findall("Function"):
            spec.functions.append(_parse_function(func_el))

    return spec


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _parse_data_field(el: ET.Element) -> DataField:
    name = el.attrib.get("name", "")
    if not name:
        raise ParserError("<Input>/<Output> element must have a 'name' attribute")
    return DataField(
        name=name,
        direction="input" if el.tag == "Input" else "output",
        data_type=el.attrib.get("type", "string"),
        required=el.attrib.get("required", "true").lower() == "true",
        default=el.attrib.get("default"),
        description=el.attrib.get("description", ""),
        min_value=el.attrib.get("min"),
        max_value=el.attrib.get("max"),
    )


def _parse_window(el: ET.Element) -> UIWindow:
    win = UIWindow(
        title=el.attrib.get("title", "Application"),
        width=int(el.attrib.get("width", "500")),
        height=int(el.attrib.get("height", "400")),
    )
    for sec_el in el.findall("Section"):
        win.sections.append(_parse_section(sec_el))
    # If no explicit sections, treat all children as one unnamed section
    if not win.sections:
        elements = [_parse_ui_element(ch) for ch in el if ch.tag != "Section"]
        if elements:
            win.sections.append(UISection(name="", elements=elements))
    return win


def _parse_section(el: ET.Element) -> UISection:
    sec = UISection(name=el.attrib.get("name", ""))
    for child in el:
        sec.elements.append(_parse_ui_element(child))
    return sec


_KNOWN_UI_TAGS = {
    "Label",
    "TextInput",
    "NumberInput",
    "CheckBox",
    "Select",
    "Button",
    "TextOutput",
}


def _parse_ui_element(el: ET.Element) -> UIElement:
    kind = el.tag
    if kind not in _KNOWN_UI_TAGS:
        raise ParserError(f"Unknown UI element <{kind}>")

    options_raw = el.attrib.get("options", "")
    options = [o.strip() for o in options_raw.split(",") if o.strip()] if options_raw else []

    return UIElement(
        kind=kind,
        text=el.attrib.get("text", ""),
        bind=el.attrib.get("bind", ""),
        action=el.attrib.get("action", ""),
        placeholder=el.attrib.get("placeholder", ""),
        default=el.attrib.get("default", ""),
        min_value=el.attrib.get("min"),
        max_value=el.attrib.get("max"),
        options=options,
    )


def _parse_function(el: ET.Element) -> LogicFunction:
    name = el.attrib.get("name", "")
    if not name:
        raise ParserError("<Function> element must have a 'name' attribute")
    pseudo_el = el.find("Pseudocode")
    pseudocode = ""
    if pseudo_el is not None and pseudo_el.text:
        pseudocode = pseudo_el.text.strip()
    return LogicFunction(name=name, pseudocode=pseudocode)

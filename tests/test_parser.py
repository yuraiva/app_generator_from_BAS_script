"""Tests for the XML parser module."""

import pytest

from xml_app_generator.parser import parse_xml, ParserError


# ---------------------------------------------------------------------------
# Minimal valid XML
# ---------------------------------------------------------------------------
MINIMAL_XML = """\
<Application name="TestApp" version="0.1">
  <Meta>
    <Title>Test</Title>
    <Description>A test app</Description>
  </Meta>
</Application>
"""


def test_parse_minimal():
    spec = parse_xml(MINIMAL_XML)
    assert spec.name == "TestApp"
    assert spec.version == "0.1"
    assert spec.title == "Test"
    assert spec.description == "A test app"
    assert spec.data_fields == []
    assert spec.functions == []


# ---------------------------------------------------------------------------
# Data fields
# ---------------------------------------------------------------------------
DATA_XML = """\
<Application name="D" version="1">
  <Data>
    <Input  name="x" type="string"  required="true"  description="input x" />
    <Input  name="y" type="integer" required="false" description="input y" min="0" max="100" />
    <Output name="z" type="float"   description="output z" />
  </Data>
</Application>
"""


def test_parse_data_fields():
    spec = parse_xml(DATA_XML)
    assert len(spec.data_fields) == 3

    x = spec.data_fields[0]
    assert x.name == "x"
    assert x.direction == "input"
    assert x.data_type == "string"
    assert x.required is True

    y = spec.data_fields[1]
    assert y.name == "y"
    assert y.required is False
    assert y.min_value == "0"
    assert y.max_value == "100"

    z = spec.data_fields[2]
    assert z.direction == "output"


# ---------------------------------------------------------------------------
# UI elements
# ---------------------------------------------------------------------------
UI_XML = """\
<Application name="U" version="1">
  <UI>
    <Window title="Test Window" width="600" height="500">
      <Section name="Sec1">
        <Label text="hello" />
        <TextInput bind="f1" placeholder="ph" />
        <Button text="Go" action="do_it" />
        <Select bind="sel" options="a,b,c" default="b" />
        <TextOutput bind="out" />
      </Section>
    </Window>
  </UI>
</Application>
"""


def test_parse_ui():
    spec = parse_xml(UI_XML)
    win = spec.window
    assert win is not None
    assert win.title == "Test Window"
    assert win.width == 600
    assert win.height == 500
    assert len(win.sections) == 1

    sec = win.sections[0]
    assert sec.name == "Sec1"
    assert len(sec.elements) == 5

    label = sec.elements[0]
    assert label.kind == "Label"
    assert label.text == "hello"

    btn = sec.elements[2]
    assert btn.kind == "Button"
    assert btn.action == "do_it"

    sel = sec.elements[3]
    assert sel.kind == "Select"
    assert sel.options == ["a", "b", "c"]
    assert sel.default == "b"


# ---------------------------------------------------------------------------
# Logic / pseudocode
# ---------------------------------------------------------------------------
LOGIC_XML = """\
<Application name="L" version="1">
  <Logic>
    <Function name="greet">
      <Pseudocode>
        SET msg TO "hello"
        PRINT msg
      </Pseudocode>
    </Function>
  </Logic>
</Application>
"""


def test_parse_logic():
    spec = parse_xml(LOGIC_XML)
    assert len(spec.functions) == 1
    fn = spec.functions[0]
    assert fn.name == "greet"
    assert "SET msg TO" in fn.pseudocode


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

def test_bad_root_tag():
    with pytest.raises(ParserError, match="Root element must be <Application>"):
        parse_xml("<NotApp />")


def test_invalid_xml():
    with pytest.raises(ParserError, match="Invalid XML"):
        parse_xml("<broken")


def test_data_field_missing_name():
    xml = '<Application name="X" version="1"><Data><Input type="string" /></Data></Application>'
    with pytest.raises(ParserError, match="must have a 'name' attribute"):
        parse_xml(xml)


def test_unknown_ui_element():
    xml = """\
<Application name="X" version="1">
  <UI><Window><Section name="s"><Slider min="0" max="10" /></Section></Window></UI>
</Application>"""
    with pytest.raises(ParserError, match="Unknown UI element"):
        parse_xml(xml)

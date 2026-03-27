"""Integration tests for the full generation pipeline."""

import ast
from pathlib import Path

from xml_app_generator.generator import generate


EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


def _assert_valid_python(code: str) -> None:
    """Verify that *code* is syntactically valid Python."""
    ast.parse(code)


def test_generate_greeting():
    xml_path = EXAMPLES_DIR / "greeting.xml"
    code = generate(xml_path)
    _assert_valid_python(code)
    assert "def generate_greeting" in code
    assert "def build_ui" in code
    assert "tk.Tk" in code


def test_generate_calculator():
    xml_path = EXAMPLES_DIR / "calculator.xml"
    code = generate(xml_path)
    _assert_valid_python(code)
    assert "def calculate" in code
    assert "def build_ui" in code


def test_generate_todo():
    xml_path = EXAMPLES_DIR / "todo_list.xml"
    code = generate(xml_path)
    _assert_valid_python(code)
    assert "def add_item" in code


def test_generate_from_string():
    xml = """\
<Application name="Inline" version="1.0">
  <Meta><Title>Inline Test</Title></Meta>
  <Data>
    <Input name="x" type="string" description="test" />
    <Output name="y" type="string" description="result" />
  </Data>
  <UI>
    <Window title="T" width="300" height="200">
      <Section name="S">
        <Label text="X:" />
        <TextInput bind="x" />
        <Button text="Run" action="do_it" />
        <TextOutput bind="y" />
      </Section>
    </Window>
  </UI>
  <Logic>
    <Function name="do_it">
      <Pseudocode>
        SET val TO input("x")
        output("y", val)
      </Pseudocode>
    </Function>
  </Logic>
</Application>"""
    code = generate(xml)
    _assert_valid_python(code)
    assert "def do_it" in code


def test_generate_to_file(tmp_path):
    xml_path = EXAMPLES_DIR / "greeting.xml"
    out_file = tmp_path / "app.py"
    code = generate(xml_path, out_file)
    assert out_file.exists()
    assert out_file.read_text(encoding="utf-8") == code

"""Tests for the BAS project emitter."""

import ast
from pathlib import Path

import pytest

from xml_app_generator.bas_parser import parse_bas_xml
from xml_app_generator.bas_emitter import emit_bas_project


MINIMAL_BAS = """\
<?xml version="1.0" encoding="UTF-8"?>
<BrowserAutomationStudioProject>
  <Script><![CDATA[
RS("InputFile", false, false)!
RESOURCE_1 = _result().get()

section(1, 1000, 1000, 0, function(){
   section_start("{\\\"n\\\":\\\"Initialize\\\"}", 0)!
   section_end()!

   section_start("{\\\"n\\\":\\\"DoWork\\\"}", 123)!
   function DoWork() {
       var data = RESOURCE_1;
   }
   section_end()!
})!
  ]]></Script>
  <ModelList>
    <Model>
      <Name>InputFile</Name>
      <Description ru="Файл данных" en="Data file"/>
      <SectionName ru="Основное" en="General"/>
      <HintVisible>0</HintVisible>
      <Hint ru="" en=""/>
      <VisibilityConditionValue></VisibilityConditionValue>
      <VisibilityConditionVariable></VisibilityConditionVariable>
      <Type>LinesFromFile</Type>
      <IsAdvanced>0</IsAdvanced>
      <Visible>1</Visible>
      <Enabled>1</Enabled>
      <AllowedTypes>LinesFromFile</AllowedTypes>
      <Value></Value>
    </Model>
    <Defaults/>
    <Model>
      <Name>Threads</Name>
      <Description ru="Потоков" en="Threads"/>
      <SectionName ru="Настройки" en="Settings"/>
      <HintVisible>0</HintVisible>
      <Hint ru="" en=""/>
      <VisibilityConditionValue></VisibilityConditionValue>
      <VisibilityConditionVariable></VisibilityConditionVariable>
      <Type>FixedInteger</Type>
      <IsAdvanced>0</IsAdvanced>
      <Visible>1</Visible>
      <Enabled>1</Enabled>
      <AllowedTypes>FixedInteger</AllowedTypes>
      <Value>2</Value>
      <MinValue>1</MinValue>
      <MaxValue>10</MaxValue>
    </Model>
    <Defaults/>
  </ModelList>
</BrowserAutomationStudioProject>
"""

BAS_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "BAS_scripts"


def test_emit_generates_files(tmp_path):
    proj = parse_bas_xml(MINIMAL_BAS)
    files = emit_bas_project(proj, tmp_path, "test_app")
    assert "main.py" in files
    assert "task.py" in files
    assert "settings_gui.py" in files
    assert "resources.py" in files
    for f in files:
        assert (tmp_path / f).exists()


def test_resources_py_valid_python(tmp_path):
    proj = parse_bas_xml(MINIMAL_BAS)
    emit_bas_project(proj, tmp_path, "test_app")
    code = (tmp_path / "resources.py").read_text(encoding="utf-8")
    ast.parse(code)
    assert "class Settings" in code
    assert "inputfile" in code
    assert "threads" in code


def test_task_py_valid_python(tmp_path):
    proj = parse_bas_xml(MINIMAL_BAS)
    emit_bas_project(proj, tmp_path, "test_app")
    code = (tmp_path / "task.py").read_text(encoding="utf-8")
    ast.parse(code)
    assert "class Task" in code
    assert "def DoWork" in code


def test_main_py_valid_python(tmp_path):
    proj = parse_bas_xml(MINIMAL_BAS)
    emit_bas_project(proj, tmp_path, "test_app")
    code = (tmp_path / "main.py").read_text(encoding="utf-8")
    ast.parse(code)
    assert "def main" in code


def test_settings_gui_valid_python(tmp_path):
    proj = parse_bas_xml(MINIMAL_BAS)
    emit_bas_project(proj, tmp_path, "test_app")
    code = (tmp_path / "settings_gui.py").read_text(encoding="utf-8")
    ast.parse(code)
    assert "class SettingsGUI" in code


@pytest.mark.skipif(
    not (BAS_SCRIPTS_DIR / "ebay_get_cards_data.xml").exists(),
    reason="BAS_scripts not available",
)
def test_emit_real_ebay(tmp_path):
    proj = parse_bas_xml(BAS_SCRIPTS_DIR / "ebay_get_cards_data.xml")
    files = emit_bas_project(proj, tmp_path / "ebay", "ebay_get_cards_data")
    assert len(files) == 4
    for f in files:
        code = (tmp_path / "ebay" / f).read_text(encoding="utf-8")
        ast.parse(code)


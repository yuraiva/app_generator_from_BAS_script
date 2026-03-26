"""Tests for the BAS XML parser."""

import pytest
from pathlib import Path

from xml_app_generator.bas_parser import parse_bas_xml, is_bas_xml, BASParserError


BAS_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "BAS_scripts"


# ---------------------------------------------------------------------------
# Inline minimal BAS XML
# ---------------------------------------------------------------------------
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
       // Process input data
       var data = RESOURCE_1;
   }
   section_end()!
})!
  ]]></Script>
  <Modules>Excel;List</Modules>
  <ModelList>
    <Model>
      <Name>InputFile</Name>
      <Description ru="Файл данных" en="Data file"/>
      <SectionName ru="Основное" en="General"/>
      <HintVisible>1</HintVisible>
      <Hint ru="Подсказка" en="Hint text"/>
      <VisibilityConditionValue></VisibilityConditionValue>
      <VisibilityConditionVariable></VisibilityConditionVariable>
      <Type>LinesFromFile</Type>
      <IsAdvanced>0</IsAdvanced>
      <Visible>1</Visible>
      <Enabled>1</Enabled>
      <AllowedTypes>LinesFromFile</AllowedTypes>
      <Filename></Filename>
      <Clean>1</Clean>
      <Read>1</Read>
      <Mix>0</Mix>
      <MaxSuccess>1</MaxSuccess>
      <MaxFail>3</MaxFail>
      <MaxSimultaneous>1</MaxSimultaneous>
      <Interval>5000</Interval>
      <ReloadInterval>0</ReloadInterval>
      <RenewInterval>-1</RenewInterval>
      <Greedy>0</Greedy>
      <Value>/path/to/data.txt</Value>
    </Model>
    <Defaults/>
    <Model>
      <Name>ThreadCount</Name>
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
      <Value>3</Value>
      <MinValue>1</MinValue>
      <MaxValue>50</MaxValue>
    </Model>
    <Defaults/>
    <Model>
      <Name>UseProxy</Name>
      <Description ru="Прокси" en="Use proxy"/>
      <SectionName ru="Настройки" en="Settings"/>
      <HintVisible>0</HintVisible>
      <Hint ru="" en=""/>
      <VisibilityConditionValue></VisibilityConditionValue>
      <VisibilityConditionVariable></VisibilityConditionVariable>
      <Type>Checkbox</Type>
      <IsAdvanced>0</IsAdvanced>
      <Visible>1</Visible>
      <Enabled>1</Enabled>
      <AllowedTypes>Checkbox</AllowedTypes>
      <Value>0</Value>
    </Model>
    <Defaults/>
    <Model>
      <Name>SaveFormat</Name>
      <Description ru="Формат" en="Format"/>
      <SectionName ru="Настройки" en="Settings"/>
      <HintVisible>0</HintVisible>
      <Hint ru="" en=""/>
      <VisibilityConditionValue></VisibilityConditionValue>
      <VisibilityConditionVariable></VisibilityConditionVariable>
      <Type>Select</Type>
      <IsAdvanced>0</IsAdvanced>
      <Visible>1</Visible>
      <Enabled>1</Enabled>
      <AllowedTypes>Select</AllowedTypes>
      <Values>txt
Excel
CSV</Values>
      <Selected>1</Selected>
      <SelectType>0</SelectType>
    </Model>
    <Defaults/>
  </ModelList>
</BrowserAutomationStudioProject>
"""


def test_is_bas_xml():
    assert is_bas_xml(MINIMAL_BAS) is True
    assert is_bas_xml("<Application name='X' />") is False


def test_parse_minimal_bas():
    proj = parse_bas_xml(MINIMAL_BAS)
    assert proj.script_raw != ""
    assert len(proj.resources) == 4
    assert len(proj.modules) == 2
    assert "Excel" in proj.modules
    assert "List" in proj.modules


def test_resource_types():
    proj = parse_bas_xml(MINIMAL_BAS)
    by_name = {r.name: r for r in proj.resources}

    inp = by_name["InputFile"]
    assert inp.resource_type == "LinesFromFile"
    assert inp.description_ru == "Файл данных"
    assert inp.hint_visible is True
    assert inp.clean is True
    assert inp.value == "/path/to/data.txt"

    tc = by_name["ThreadCount"]
    assert tc.resource_type == "FixedInteger"
    assert tc.value == "3"
    assert tc.min_value == "1"
    assert tc.max_value == "50"

    up = by_name["UseProxy"]
    assert up.resource_type == "Checkbox"
    assert up.value == "0"

    sf = by_name["SaveFormat"]
    assert sf.resource_type == "Select"
    assert sf.options == ["txt", "Excel", "CSV"]
    assert sf.selected == 1


def test_extract_functions():
    proj = parse_bas_xml(MINIMAL_BAS)
    func_names = [f.name for f in proj.functions]
    assert "DoWork" in func_names


def test_extract_resource_refs():
    proj = parse_bas_xml(MINIMAL_BAS)
    assert "InputFile" in proj.resource_refs


def test_extract_section_names():
    proj = parse_bas_xml(MINIMAL_BAS)
    assert "Initialize" in proj.section_names
    assert "DoWork" in proj.section_names


def test_error_wrong_root():
    with pytest.raises(BASParserError, match="Expected"):
        parse_bas_xml("<Application />")


# ---------------------------------------------------------------------------
# Real BAS files (if available)
# ---------------------------------------------------------------------------

@pytest.mark.skipif(
    not (BAS_SCRIPTS_DIR / "ebay_get_cards_data.xml").exists(),
    reason="BAS_scripts not available",
)
def test_parse_real_ebay():
    proj = parse_bas_xml(BAS_SCRIPTS_DIR / "ebay_get_cards_data.xml")
    assert len(proj.resources) > 5
    assert len(proj.functions) > 5
    # Check some known resources
    names = [r.name for r in proj.resources]
    assert "ThreadsNumber" in names
    assert "WriteDebug" in names


@pytest.mark.skipif(
    not (BAS_SCRIPTS_DIR / "get_search_resulns_from_google.xml").exists(),
    reason="BAS_scripts not available",
)
def test_parse_real_google_search():
    proj = parse_bas_xml(BAS_SCRIPTS_DIR / "get_search_resulns_from_google.xml")
    assert len(proj.resources) >= 0
    assert len(proj.functions) > 0

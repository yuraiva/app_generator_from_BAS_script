"""Tests for the pseudocode translator."""

from xml_app_generator.pseudocode import translate


def test_set_variable():
    result = translate("SET x TO 42")
    assert result.strip() == "x = 42"


def test_if_else():
    code = """\
IF x > 10 THEN
  SET y TO 1
ELSE
  SET y TO 0
END IF"""
    result = translate(code)
    lines = result.splitlines()
    assert lines[0] == "if x > 10:"
    assert lines[1] == "    y = 1"
    assert lines[2] == "else:"
    assert lines[3] == "    y = 0"


def test_elif():
    code = """\
IF x > 10 THEN
  SET y TO 1
ELSE IF x > 5 THEN
  SET y TO 2
ELSE
  SET y TO 0
END IF"""
    result = translate(code)
    assert "elif x > 5:" in result


def test_for_loop():
    code = """\
FOR i FROM 1 TO 10 DO
  PRINT i
END FOR"""
    result = translate(code)
    assert "for i in range(1, 10 + 1):" in result
    assert "    print(i)" in result


def test_while_loop():
    code = """\
WHILE x > 0 DO
  SET x TO x - 1
END WHILE"""
    result = translate(code)
    assert "while x > 0:" in result
    assert "    x = x - 1" in result


def test_call():
    result = translate('CALL my_func(a, b)')
    assert result.strip() == "my_func(a, b)"


def test_return():
    result = translate("RETURN x + 1")
    assert result.strip() == "return x + 1"


def test_print():
    result = translate('PRINT "hello"')
    assert result.strip() == 'print("hello")'


def test_boolean_operators():
    result = translate("SET ok TO x > 0 AND y > 0 OR NOT z")
    assert "and" in result
    assert "or" in result
    assert "not" in result


def test_nested_if_for():
    code = """\
FOR i FROM 1 TO 5 DO
  IF i > 3 THEN
    PRINT i
  END IF
END FOR"""
    result = translate(code)
    lines = [l for l in result.splitlines() if l.strip()]
    assert lines[0] == "for i in range(1, 5 + 1):"
    assert lines[1] == "    if i > 3:"
    assert lines[2] == "        print(i)"


def test_empty_pseudocode():
    result = translate("")
    assert result.strip() == ""


def test_comments_preserved():
    result = translate("# this is a comment")
    assert result.strip() == "# this is a comment"


def test_mod_operator():
    result = translate("SET r TO x MOD 2")
    assert "x % 2" in result


def test_not_equal():
    result = translate("IF x <> 0 THEN\n  PRINT x\nEND IF")
    assert "!=" in result

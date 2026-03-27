# XML Application Generator

Generate runnable Python/tkinter applications from XML specification files.

## Overview

The generator reads an XML file that describes:

- **Pseudocode** -- application logic written in a simple, readable syntax
- **Data definitions** -- input and output fields with types and constraints
- **UI elements** -- windows, sections, labels, inputs, buttons, outputs

It then produces a standalone `.py` file that uses only the standard-library `tkinter` module (zero external dependencies at runtime).

## Quick start

```bash
# Generate from an XML spec
python -m xml_app_generator examples/greeting.xml -o greeting_app.py

# Run the generated application
python greeting_app.py
```

## XML specification format

```xml
<?xml version="1.0" encoding="utf-8"?>
<Application name="MyApp" version="1.0">
  <Meta>
    <Title>My Application</Title>
    <Description>What the app does</Description>
  </Meta>

  <Data>
    <Input  name="username" type="string" required="true" description="User name" />
    <Output name="greeting" type="string" description="Result message" />
  </Data>

  <UI>
    <Window title="Main Window" width="450" height="300">
      <Section name="User Info">
        <Label text="Enter your name:" />
        <TextInput bind="username" placeholder="Name" />
        <Button text="Greet" action="greet" />
        <TextOutput bind="greeting" />
      </Section>
    </Window>
  </UI>

  <Logic>
    <Function name="greet">
      <Pseudocode>
        SET name TO input("username")
        output("greeting", "Hello, " + name + "!")
      </Pseudocode>
    </Function>
  </Logic>
</Application>
```

### Supported data types

| Type      | Description          |
|-----------|----------------------|
| `string`  | Text value           |
| `integer` | Whole number         |
| `float`   | Decimal number       |
| `boolean` | True / False         |

### Supported UI elements

| Element       | Attributes                           | Description                |
|---------------|--------------------------------------|----------------------------|
| `Label`       | `text`                               | Static text label          |
| `TextInput`   | `bind`, `placeholder`                | Single-line text entry     |
| `NumberInput`  | `bind`, `min`, `max`, `default`     | Numeric spinner            |
| `CheckBox`    | `bind`, `text`                       | Boolean toggle             |
| `Select`      | `bind`, `options` (comma-sep), `default` | Dropdown list          |
| `Button`      | `text`, `action`                     | Triggers a logic function  |
| `TextOutput`  | `bind`                               | Read-only output display   |

### Pseudocode syntax

| Construct | Example |
|-----------|---------|
| Assignment | `SET x TO 42` |
| Conditional | `IF x > 0 THEN ... ELSE IF ... ELSE ... END IF` |
| For loop | `FOR i FROM 1 TO 10 DO ... END FOR` |
| While loop | `WHILE x > 0 DO ... END WHILE` |
| Function call | `CALL my_func(a, b)` |
| Return | `RETURN value` |
| Print | `PRINT "hello"` |
| Read field | `input("field_name")` |
| Write field | `output("field_name", value)` |
| Boolean ops | `AND`, `OR`, `NOT`, `TRUE`, `FALSE` |
| Comparison | `=`, `<>` (not equal), `<`, `>`, `MOD` |

## BAS (Browser Automation Studio) project support

The generator also supports BAS project XML files (`<BrowserAutomationStudioProject>`).
It auto-detects the format and generates a Python project directory with:

- `resources.py` -- Settings dataclass from the ModelList
- `settings_gui.py` -- tkinter GUI for configuring all resources
- `task.py` -- Task class with function stubs extracted from the BAS script (requires manual implementation of BAS logic)
- `main.py` -- entry point (GUI then task)

```bash
# Generate from a BAS project XML
python -m xml_app_generator BAS_scripts/ebay_get_cards_data.xml -o ebay_project/

# Run the generated project
python ebay_project/main.py
```

The generated `task.py` includes:
- All function names extracted from the BAS script
- Resource references documented as comments
- High-level execution flow (section names)
- Stub methods with `NotImplementedError` for each BAS function to implement

### Supported BAS ModelList types

| Type | Generated widget |
|------|-----------------|
| `FixedString` | Text entry |
| `FixedInteger` | Spinbox with min/max |
| `Checkbox` | Checkbutton |
| `Select` | Combobox dropdown |
| `LinesFromFile` | Text entry + file browse button |
| `FilesFromDirectory` | Text entry + directory browse button |

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

## Examples

See the `examples/` directory for custom XML specifications:

- `greeting.xml` -- personalised greeting generator
- `calculator.xml` -- basic arithmetic calculator
- `todo_list.xml` -- minimal to-do list

See `BAS_scripts/` for real BAS project XML files that can be converted.

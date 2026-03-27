Дякую за надані приклади! Тепер я розумію повну структуру BAS XML. Це значно розширює можливості генератора. Дозвольте проаналізувати ключові компоненти:

## Аналіз структури BAS XML

### 1. **Основна структура** (`<BrowserAutomationStudioProject>`)

```xml
<BrowserAutomationStudioProject>
    <Script><![CDATA[...]]></Script>           <!-- BAS JavaScript код -->
    <ModelList>...</ModelList>                 <!-- GUI ресурси/налаштування -->
    <Modules>...</Modules>                     <!-- Підключені модулі -->
    <EmbeddedData>...</EmbeddedData>           <!-- Вбудовані скрипти (Node.js) -->
    <SettingsWorker>...</SettingsWorker>       <!-- Налаштування браузера -->
    <ChromeCommandLine>...</ChromeCommandLine> <!-- Параметри запуску -->
</BrowserAutomationStudioProject>
```

### 2. **ModelList - GUI ресурси**

Це найважливіша частина для генерації UI. Кожен `<Model>` описує один елемент керування:

| Тип | XML атрибути | Відповідний GUI |
|-----|-------------|-----------------|
| `FixedString` | Value, NotEmpty, MultiLine | Text entry |
| `FixedInteger` | Value, MinValue, MaxValue | Spinbox |
| `Checkbox` | Value (0/1) | Checkbutton |
| `Select` | Values, Selected | Combobox |
| `LinesFromFile` | Filename, Clean, Read, Mix | File picker + text |
| `FilesFromDirectory` | FilesFromDirectory, Wildcard | Directory picker |

**Приклад з ebay_get_cards_data.xml:**
```xml
<Model>
    <Name>Как парсим?</Name>
    <Description ru="Как парсим?" en="Как парсим?"/>
    <SectionName ru="Алгоритм" en=""/>
    <Type>Select</Type>
    <Visible>1</Visible>
    <Enabled>1</Enabled>
    <Values>Прямые URL
Поисковый запрос</Values>
    <Selected>0</Selected>
</Model>
```

### 3. **Умови видимості (Visibility Conditions)**

Дуже важлива особливість BAS - поля можуть з'являтися/зникати залежно від значень інших полів:

```xml
<VisibilityConditionValue>Поисковый запрос</VisibilityConditionValue>
<VisibilityConditionVariable>Как парсим?</VisibilityConditionVariable>
```

### 4. **Script - BAS JavaScript код**

Код містить:
- **Функції**: `function Test_GetJsonPageDataCode()`
- **Секції**: `section_start("\u007b\u0022n\u0022:\u0022Initialize\u0022\u007d", 0)`
- **Дії**: закодовані в `/*Dat:eyJzIjoi...*/` (base64 JSON)

### 5. **EmbeddedData - Node.js скрипти**

Складні обчислення виносяться в Node.js модулі:
```xml
<EmbeddedData><![CDATA[[{
    "data": "//=== Get data page to json ================\r\nconst { JSONPath } = require('jsonpath-plus');\r\n...",
    "data_name": "8h4trjamwmk",
    "language_name": "Node",
    "language_version": "22.11.0"
}]]]></EmbeddedData>
```

### 6. **Modules - Підключені бібліотеки**

```xml
<Modules>
    <Module Name="List"><![CDATA[UEsDBBQACAAIAKdkclkj7uGUHgAAACIAAAAbAAAA...]]></Module>
</Modules>
```

Це base64-encoded DLL/бібліотеки для роботи зі списками, Excel, тощо.

---

## Оновлений план генерації BAS-сумісних проектів

### Розширення `bas_parser.py`:

```python
@dataclass
class BASResource:
    name: str
    resource_type: str          # FixedString, FixedInteger, Checkbox, Select, LinesFromFile, FilesFromDirectory
    description_ru: str = ""
    description_en: str = ""
    section_ru: str = ""
    section_en: str = ""
    value: str = ""
    visible: bool = True
    enabled: bool = True
    
    # Visibility conditions
    visibility_condition_variable: str = ""
    visibility_condition_value: str = ""
    
    # For FixedInteger
    min_value: Optional[str] = None
    max_value: Optional[str] = None
    
    # For FixedString
    not_empty: bool = False
    multiline: bool = False
    
    # For Select
    options: List[str] = field(default_factory=list)
    selected: int = 0
    
    # For LinesFromFile / FilesFromDirectory
    filename: str = ""
    clean: bool = False
    read: bool = True
    mix: bool = False
    max_success: int = 1
    max_fail: int = 3
    max_simultaneous: int = 1
    interval: int = 5000
```

### Нова структура генерації для BAS:

```
generated_project/
├── main.py                 # Entry point
├── resources.py            # Settings dataclass (всі ресурси)
├── settings_gui.py         # tkinter GUI з усіма елементами
├── task.py                 # Функції-заглушки з BAS скрипта
├── modules/                # Динамічні модулі
│   ├── list.py             # Робота зі списками
│   ├── excel.py            # Excel операції
│   └── ...
└── embedded/               # Node.js скрипти
    └── script_<name>.js
```

### Розширення `bas_emitter.py` для підтримки visibility conditions:


## Аналіз GUI

### Видимі елементи:

1. **Заголовок**: "Пожалуйста введите ресурсы"

2. **Файл - Настройки** (секція LabelFrame)

3. **Папка с профилями** (FilesFromDirectory)
   - Поле введення шляху
   - Кнопка "..."
   - Значення: `D:/Projects/BAS/Liftapp_ai/profiles`

4. **Папка с исходными изображениями** (FilesFromDirectory)
   - Поле введення
   - Кнопка "..."
   - Значення: `?projects/BAS/Photooroom/temp13jpg – копия`

5. **Папка для обработки изображений** (FilesFromDirectory)
   - Поле введення
   - Кнопка "..."
   - Значення: `D:/Projects/BAS/Liftapp_ai/images_result`

6. **Количество потоков** (FixedInteger)
   - Spinbox з полем введення
   - Значення: `3`

7. **Имитировать случайные движения** (Checkbox)
   - Галочка (не відмічена)
   - Текст поруч

8. **Коэффициент задержек** (FixedInteger)
   - Spinbox
   - Значення: `1`

9. **Растягивать изображение по размеру полотна** (Checkbox)
   - Галочка (не відмічена)

---

## Відповідність BAS ModelList

Цей GUI відповідає такій структурі ModelList у BAS:

```xml
<ModelList>
    <Model>
        <Name>Папка с профилями</Name>
        <Description ru="Папка с профилями"/>
        <SectionName ru="Файл - Настройки"/>
        <Type>FilesFromDirectory</Type>
        <Visible>1</Visible>
        <Enabled>1</Enabled>
        <FilesFromDirectory>D:/Projects/BAS/Liftapp_ai/profiles</FilesFromDirectory>
    </Model>

    <Model>
        <Name>Папка с исходными изображениями</Name>
        <Type>FilesFromDirectory</Type>
        <FilesFromDirectory>?projects/BAS/Photooroom/temp13jpg – копия</FilesFromDirectory>
    </Model>

    <Model>
        <Name>Папка для обработки изображений</Name>
        <Type>FilesFromDirectory</Type>
        <FilesFromDirectory>D:/Projects/BAS/Liftapp_ai/images_result</FilesFromDirectory>
    </Model>

    <Model>
        <Name>Количество потоков</Name>
        <Type>FixedInteger</Type>
        <Value>3</Value>
        <MinValue>1</MinValue>
        <MaxValue>100</MaxValue>
    </Model>

    <Model>
        <Name>Имитировать случайные движения</Name>
        <Type>Checkbox</Type>
        <Value>0</Value>
    </Model>

    <Model>
        <Name>Коэффициент задержек</Name>
        <Type>FixedInteger</Type>
        <Value>1</Value>
        <MinValue>0</MinValue>
        <MaxValue>10</MaxValue>
    </Model>

    <Model>
        <Name>Растягивать изображение по размеру полотна</Name>
        <Type>Checkbox</Type>
        <Value>0</Value>
    </Model>
</ModelList>
```

---

## Код генерації GUI

### 1. Секції (LabelFrame) без вкладок

```python
def _emit_sectioned_gui(project: BASProject) -> str:
    """
    Генерує GUI з групуванням за секціями.
    Якщо секцій немає - всі поля в одному фреймі.
    """
    # Групуємо ресурси за секціями
    sections = {}
    for res in project.resources:
        section = res.section_ru or ""
        if section not in sections:
            sections[section] = []
        sections[section].append(res)
    
    code = []
    code.append("class SettingsGUI:")
    code.append("    def __init__(self, root: tk.Tk):")
    code.append("        self.root = root")
    code.append("        self.root.title('Application Settings')")
    code.append("        self.root.geometry('600x500')")
    code.append("        self.confirmed = False")
    code.append("        self.vars = {}")
    code.append("        self.widgets = {}")
    code.append("")
    code.append("        main = ttk.Frame(root, padding=10)")
    code.append("        main.pack(fill='both', expand=True)")
    code.append("")
    
    # Якщо є секції - створюємо LabelFrame для кожної
    if len(sections) > 1 or (len(sections) == 1 and "" not in sections):
        # Створюємо контейнер для прокрутки
        code.append("        canvas = tk.Canvas(main)")
        code.append("        scrollbar = ttk.Scrollbar(main, orient='vertical', command=canvas.yview)")
        code.append("        scrollable_frame = ttk.Frame(canvas)")
        code.append("")
        code.append("        scrollable_frame.bind(")
        code.append("            '<Configure>',")
        code.append("            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))")
        code.append("        )")
        code.append("")
        code.append("        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')")
        code.append("        canvas.configure(yscrollcommand=scrollbar.set)")
        code.append("")
        code.append("        canvas.pack(side='left', fill='both', expand=True)")
        code.append("        scrollbar.pack(side='right', fill='y')")
        code.append("")
        container = "scrollable_frame"
        
        for section_name, resources in sections.items():
            if section_name:
                code.append(f"        # --- Section: {section_name} ---")
                code.append(f"        section_frame = ttk.LabelFrame({container}, text='{section_name}', padding=8)")
                code.append(f"        section_frame.pack(fill='x', padx=5, pady=5)")
                code.append(f"        self._build_section(section_frame, resources)")
            else:
                # Безіменна секція - просто додаємо в контейнер
                code.append(f"        self._build_section({container}, resources)")
    else:
        # Немає секцій - всі поля в одному фреймі
        resources = sections.get("", [])
        code.append("        self._build_section(main, resources)")
    
    # Кнопка Start
    code.append("")
    code.append("        ttk.Button(main, text='Start', command=self._on_start).pack(pady=10)")
    code.append("")
    code.append("    def _build_section(self, parent, resources):")
    code.append("        \"\"\"Build widgets for a section.\"\"\"")
    code.append("        for i, res in enumerate(resources):")
    code.append("            self._add_widget(parent, res, i)")
    code.append("")
    
    return "\n".join(code)
```

### 2. Генерація окремого віджета

```python
def _emit_widget_code(res: BASResource, row: int) -> str:
    """Генерує код для одного віджета."""
    py_name = _to_python_name(res.name)
    
    if res.resource_type == "FilesFromDirectory":
        return f"""
        # {res.name}
        ttk.Label(parent, text="{res.description_ru or res.name}:").grid(row={row}, column=0, sticky='w', pady=2)
        frame_{py_name} = ttk.Frame(parent)
        frame_{py_name}.grid(row={row}, column=1, sticky='ew', pady=2)
        self.vars['{py_name}'] = tk.StringVar(value='{res.value}')
        ttk.Entry(frame_{py_name}, textvariable=self.vars['{py_name}'], width=40).pack(side='left', fill='x', expand=True)
        ttk.Button(frame_{py_name}, text='...', width=3, 
                   command=lambda: self.vars['{py_name}'].set(
                       filedialog.askdirectory() or self.vars['{py_name}'].get()
                   )).pack(side='right')
        """
    
    elif res.resource_type == "LinesFromFile":
        return f"""
        # {res.name}
        ttk.Label(parent, text="{res.description_ru or res.name}:").grid(row={row}, column=0, sticky='w', pady=2)
        frame_{py_name} = ttk.Frame(parent)
        frame_{py_name}.grid(row={row}, column=1, sticky='ew', pady=2)
        self.vars['{py_name}'] = tk.StringVar(value='{res.filename}')
        ttk.Entry(frame_{py_name}, textvariable=self.vars['{py_name}'], width=40).pack(side='left', fill='x', expand=True)
        ttk.Button(frame_{py_name}, text='...', width=3,
                   command=lambda: self.vars['{py_name}'].set(
                       filedialog.askopenfilename() or self.vars['{py_name}'].get()
                   )).pack(side='right')
        """
    
    elif res.resource_type == "FixedInteger":
        min_val = res.min_value or "0"
        max_val = res.max_value or "999999"
        return f"""
        # {res.name}
        ttk.Label(parent, text="{res.description_ru or res.name}:").grid(row={row}, column=0, sticky='w', pady=2)
        self.vars['{py_name}'] = tk.IntVar(value={res.value or 0})
        ttk.Spinbox(parent, from_={min_val}, to={max_val}, 
                    textvariable=self.vars['{py_name}'], width=10).grid(row={row}, column=1, sticky='w', pady=2)
        """
    
    elif res.resource_type == "Checkbox":
        default = "True" if res.value == "1" else "False"
        return f"""
        # {res.name}
        self.vars['{py_name}'] = tk.BooleanVar(value={default})
        ttk.Checkbutton(parent, text="{res.description_ru or res.name}", 
                        variable=self.vars['{py_name}']).grid(row={row}, column=0, columnspan=2, sticky='w', pady=2)
        """
    
    elif res.resource_type == "Select":
        options = res.options
        default = options[res.selected] if options and 0 <= res.selected < len(options) else ""
        return f"""
        # {res.name}
        ttk.Label(parent, text="{res.description_ru or res.name}:").grid(row={row}, column=0, sticky='w', pady=2)
        self.vars['{py_name}'] = tk.StringVar(value='{default}')
        ttk.Combobox(parent, textvariable=self.vars['{py_name}'], 
                     values={options}, state='readonly', width=30).grid(row={row}, column=1, sticky='w', pady=2)
        """
    
    else:  # FixedString
        return f"""
        # {res.name}
        ttk.Label(parent, text="{res.description_ru or res.name}:").grid(row={row}, column=0, sticky='w', pady=2)
        self.vars['{py_name}'] = tk.StringVar(value='{res.value}')
        ttk.Entry(parent, textvariable=self.vars['{py_name}'], width=40).grid(row={row}, column=1, sticky='ew', pady=2)
        """
```

### 3. Підтримка підказок (Hint)

```python
def _emit_hint_support(res: BASResource) -> str:
    """Додає підказку при наведенні миші."""
    hint = res.hint_ru or res.hint_en or ""
    if not hint:
        return ""
    
    return f"""
    # Hint for {res.name}
    self.tooltip_{py_name} = ToolTip(self.widgets['{py_name}'], text="{hint}")
    """

# Додаємо клас ToolTip
_TOOLTIP_CODE = '''
class ToolTip:
    """Create a tooltip for a given widget."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind('<Enter>', self.show_tip)
        widget.bind('<Leave>', self.hide_tip)
    
    def show_tip(self, event):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        self.tip_window = tk.Toplevel(self.widget)
        self.tip_window.wm_overrideredirect(True)
        self.tip_window.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tip_window, text=self.text, 
                         background="#ffffe0", relief="solid", borderwidth=1)
        label.pack()
    
    def hide_tip(self, event):
        if self.tip_window:
            self.tip_window.destroy()
        self.tip_window = None
'''
```

### 4. Генерація Settings класу

```python
def _emit_resources_module(project: BASProject) -> str:
    """Генерує resources.py з dataclass Settings."""
    lines = [
        '"""',
        "Auto-generated resource / settings definitions.",
        "",
        "Each field corresponds to a <Model> from the BAS ModelList.",
        '"""',
        "",
        "from dataclasses import dataclass, field",
        "from typing import Optional, List",
        "",
        "",
        "@dataclass",
        "class Settings:",
        '    """Application settings populated from the GUI."""',
        "",
    ]
    
    for res in project.resources:
        py_name = _to_python_name(res.name)
        comment = res.description_ru or res.description_en or res.name
        type_hint, default = _resource_type_hint(res)
        lines.append(f"    {py_name}: {type_hint} = {default}  # {comment}")
    
    return "\n".join(lines)
```

---

## Приклад згенерованого GUI для скріншота

```python
class SettingsGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Application Settings")
        self.root.geometry("600x500")
        self.confirmed = False
        self.vars = {}
        self.widgets = {}
        
        main = ttk.Frame(root, padding=10)
        main.pack(fill='both', expand=True)
        
        # Section: Файл - Настройки
        section_frame = ttk.LabelFrame(main, text="Файл - Настройки", padding=8)
        section_frame.pack(fill='x', padx=5, pady=5)
        
        # Папка с профилями
        ttk.Label(section_frame, text="Папка с профилями:").grid(row=0, column=0, sticky='w', pady=2)
        frame_profiles = ttk.Frame(section_frame)
        frame_profiles.grid(row=0, column=1, sticky='ew', pady=2)
        self.vars['profiles_folder'] = tk.StringVar(value="D:/Projects/BAS/Liftapp_ai/profiles")
        ttk.Entry(frame_profiles, textvariable=self.vars['profiles_folder'], width=40).pack(side='left', fill='x', expand=True)
        ttk.Button(frame_profiles, text='...', width=3,
                   command=lambda: self.vars['profiles_folder'].set(
                       filedialog.askdirectory() or self.vars['profiles_folder'].get()
                   )).pack(side='right')
        
        # Папка с исходными изображениями
        ttk.Label(section_frame, text="Папка с исходными изображениями:").grid(row=1, column=0, sticky='w', pady=2)
        frame_source = ttk.Frame(section_frame)
        frame_source.grid(row=1, column=1, sticky='ew', pady=2)
        self.vars['source_folder'] = tk.StringVar(value="?projects/BAS/Photooroom/temp13jpg – копия")
        ttk.Entry(frame_source, textvariable=self.vars['source_folder'], width=40).pack(side='left', fill='x', expand=True)
        ttk.Button(frame_source, text='...', width=3,
                   command=lambda: self.vars['source_folder'].set(
                       filedialog.askdirectory() or self.vars['source_folder'].get()
                   )).pack(side='right')
        
        # Папка для обработки изображений
        ttk.Label(section_frame, text="Папка для обработки изображений:").grid(row=2, column=0, sticky='w', pady=2)
        frame_result = ttk.Frame(section_frame)
        frame_result.grid(row=2, column=1, sticky='ew', pady=2)
        self.vars['result_folder'] = tk.StringVar(value="D:/Projects/BAS/Liftapp_ai/images_result")
        ttk.Entry(frame_result, textvariable=self.vars['result_folder'], width=40).pack(side='left', fill='x', expand=True)
        ttk.Button(frame_result, text='...', width=3,
                   command=lambda: self.vars['result_folder'].set(
                       filedialog.askdirectory() or self.vars['result_folder'].get()
                   )).pack(side='right')
        
        # Количество потоков
        ttk.Label(section_frame, text="Количество потоков:").grid(row=3, column=0, sticky='w', pady=2)
        self.vars['threads'] = tk.IntVar(value=3)
        ttk.Spinbox(section_frame, from_=1, to=100, textvariable=self.vars['threads'], width=10).grid(row=3, column=1, sticky='w', pady=2)
        
        # Имитировать случайные движения
        self.vars['random_moves'] = tk.BooleanVar(value=False)
        ttk.Checkbutton(section_frame, text="Имитировать случайные движения", 
                        variable=self.vars['random_moves']).grid(row=4, column=0, columnspan=2, sticky='w', pady=2)
        
        # Коэффициент задержек
        ttk.Label(section_frame, text="Коэффициент задержек:").grid(row=5, column=0, sticky='w', pady=2)
        self.vars['delay_factor'] = tk.IntVar(value=1)
        ttk.Spinbox(section_frame, from_=0, to=10, textvariable=self.vars['delay_factor'], width=10).grid(row=5, column=1, sticky='w', pady=2)
        
        # Растягивать изображение по размеру полотна
        self.vars['stretch_image'] = tk.BooleanVar(value=False)
        ttk.Checkbutton(section_frame, text="Растягивать изображение по размеру полотна", 
                        variable=self.vars['stretch_image']).grid(row=6, column=0, columnspan=2, sticky='w', pady=2)
        
        ttk.Button(main, text="Start", command=self._on_start).pack(pady=10)
    
    def _on_start(self):
        self.confirmed = True
        self.root.destroy()
```

---

## Ключові висновки для реалізації

1. **Секції - це LabelFrame**  
   Якщо є секції, кожна отримує свій LabelFrame. Якщо ні - всі поля в основному фреймі.

2. **Вкладки (Notebook)**  
   Якщо секцій багато, можна використовувати Notebook. Але на скріншоті вкладок немає.

3. **FilesFromDirectory vs LinesFromFile**  
   - FilesFromDirectory: вибір папки (`askdirectory`)
   - LinesFromFile: вибір файлу (`askopenfilename`)

4. **Spinbox для чисел**  
   FixedInteger генерує `ttk.Spinbox` з `from_` та `to`.

5. **Checkbox**  
   Простий `ttk.Checkbutton` з `BooleanVar`.

6. **Підказки (Hint)**  
   Можна додати ToolTip при наведенні.

7. **Прокрутка**  
   Якщо багато полів, додаємо Canvas + Scrollbar.

Це дозволить генерувати GUI, ідентичний до BAS, з усіма типами полів та їх поведінкою.
---

## Оновлений TODO_plan.md для BAS-сумісності

```markdown
## Фаза 2.5: Розширена підтримка BAS ModelList (Тиждень 2.5)

### 2.5.1 Парсинг повної структури ModelList

**Завдання:**
- [ ] Додати підтримку всіх типів ресурсів
- [ ] Реалізувати парсинг умов видимості
- [ ] Додати підтримку секцій (SectionName)
- [ ] Реалізувати multi-select (SelectType=2)

### 2.5.2 Генерація GUI з умовами видимості

**Завдання:**
- [ ] Створити динамічні віджети, що реагують на зміни
- [ ] Реалізувати групування за секціями (Notebook)
- [ ] Додати підтримку Hint (підказки)
- [ ] Реалізувати валідацію полів (NotEmpty, MinValue, MaxValue)

### 2.5.3 Підтримка LinesFromFile та FilesFromDirectory

**Завдання:**
- [ ] Додати кнопку "Browse" для вибору файлу/папки
- [ ] Реалізувати Clean, Read, Mix параметри
- [ ] Додати обробку MaxSuccess, MaxFail, MaxSimultaneous
- [ ] Реалізувати інтервал між завантаженнями

## Фаза 2.6: Парсинг BAS Script (Тиждень 3)

### 2.6.1 Аналіз закодованих дій

**Завдання:**
- [ ] Розпарсити `/*Dat:eyJzIjoi...*/` формат
- [ ] Декодувати base64 та JSON
- [ ] Витягти тип дії (action type) та параметри
- [ ] Побудувати AST BAS скрипта

### 2.6.2 Конвертація BAS дій у Python

**Завдання:**
- [ ] Маппінг BAS action types на Python методи:
  - `load` → `browser.get(url)`
  - `click` → `browser.click(selector)`
  - `type` → `browser.type_text(selector, text)`
  - `wait_element` → `waiter.wait_for_css(selector)`
  - `exist` → `browser.exists(selector)`
  - `log` → `logger.info()`
- [ ] Генерація Python коду з використанням модулів

## Фаза 2.7: Підтримка EmbeddedData (Node.js) (Тиждень 3.5)

### 2.7.1 Виділення Node.js скриптів

**Завдання:**
- [ ] Парсинг EmbeddedData секції
- [ ] Збереження Node.js скриптів в окремі файли
- [ ] Генерація обгортки для виклику через subprocess

### 2.7.2 Інтеграція Node.js з Python

**Завдання:**
- [ ] Створити механізм передачі даних між Python та Node.js
- [ ] Реалізувати JSON-RPC або stdin/stdout комунікацію
- [ ] Додати обробку таймаутів та помилок

## Фаза 2.8: Підтримка Modules (DLL/бібліотеки) (Тиждень 4)

### 2.8.1 Декодування модулів

**Завдання:**
- [ ] Розпарсити base64-encoded модулів
- [ ] Визначити тип модуля (List, Excel, тощо)
- [ ] Зберегти модулі в окремі файли

### 2.8.2 Генерація Python аналогів модулів

**Завдання:**
- [ ] Створити Python реалізації для:
  - List (робота зі списками) - вже є в модулях
  - Excel (читання/запис)
  - JSON
  - XPath
- [ ] Використовувати стандартну бібліотеку де можливо
```

---

## Ключові висновки для розробки

1. **BAS XML - це повна специфікація GUI**  
   Кожен `<Model>` описує елемент керування з усіма параметрами, включаючи умови видимості, секції, підказки.

2. **JavaScript код закодований у base64**  
   Дії (`/*Dat:...*/`) містять повну інформацію про операції.

3. **Вбудовані Node.js скрипти**  
   Специфіні обчислення можуть бути винесені в Node.js вбудовані скрипти.

4. **Модулі - це окремі бібліотеки**  
   Кожен модуль (List, Excel) має власний API, який потрібно імплементувати.

5. **Ієрархічна структура скрипта**  
   Функції, секції, цикли - все це можна відтворити в Python.

Ця інформація дозволяє створити повноцінний генератор, який конвертує будь-який BAS проект у виконуваний Python код з tkinter GUI.